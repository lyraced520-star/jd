import argparse
import os
import cv2
import glob
import numpy as np
import torch
import h5py
from tqdm import tqdm
from easydict import EasyDict as edict
from flow.RAFT.core.raft import RAFT
from flow.RAFT.core.utils_core.utils import InputPadder

import matplotlib.pyplot as plt
plt.ion()
fig, axes = plt.subplots(1, 1, figsize=(18, 6))

def vis_flow_image(image1, image2, flow_up):
    # Detach and move to CPU if necessary
    image1_np = image1[0].permute(1, 2, 0).cpu().numpy()  # Convert to (H, W, C)
    image2_np = image2[0].permute(1, 2, 0).cpu().numpy()  # Convert to (H, W, C)
    flow_up_np = flow_up[0].permute(1, 2, 0).cpu().numpy()  # Convert to (H, W, 2)

    # # Convert flow to RGB representation for visualization
    flow_magnitude, flow_angle = cv2.cartToPolar(flow_up_np[..., 0], flow_up_np[..., 1])
    hsv = np.zeros((flow_up_np.shape[0], flow_up_np.shape[1], 3), dtype=np.uint8)
    hsv[..., 0] = flow_angle * 180 / np.pi / 2  # Hue: angle of the flow
    hsv[..., 1] = 255  # Saturation
    hsv[..., 2] = cv2.normalize(flow_magnitude, None, 0, 255, cv2.NORM_MINMAX)  # Value: magnitude of the flow
    flow_rgb = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    # # Convert flow to magnitude for visualization
    # flow_magnitude, flow_angle = cv2.cartToPolar(flow_up_np[..., 0], flow_up_np[..., 1])
    #
    # # Normalize flow magnitude to [0, 255] for visualization
    # flow_magnitude_normalized = cv2.normalize(flow_angle, None, 0, 255, cv2.NORM_MINMAX)
    # flow_magnitude_visual = flow_magnitude_normalized.astype(np.uint8)
    # flow_magnitude_visual = cv2.applyColorMap(flow_magnitude_visual, cv2.COLORMAP_JET)

    # Resize images to (360, 640)
    image1_resized = cv2.resize((image1_np).astype(np.uint8), (640, 360))
    image2_resized = cv2.resize((image2_np).astype(np.uint8), (640, 360))
    flow_resized = cv2.resize(flow_rgb, (640, 360))

    # Concatenate images horizontally
    concatenated_image = np.concatenate((image1_resized, image2_resized, flow_resized), axis=1)

    axes.clear()
    axes.imshow(concatenated_image)
    axes.set_title('Blended Image')
    axes.axis('off')

    plt.pause(0.1)

    # Display the concatenated image using OpenCV
    # cv2.imshow('Optical Flow Visualization', concatenated_image)

    # Wait for a short time to create a video effect (wait for 1 ms)
    # if cv2.waitKey(50) & 0xFF == ord('q'):
    #     exit()

class DynamicDegree:
    def __init__(self, args, device):
        self.args = args
        self.device = device
        self.load_model()

    def load_model(self):
        self.model = RAFT(self.args)
        ckpt = torch.load(self.args.model, map_location="cpu")
        new_ckpt = {k.replace('module.', ''): v for k, v in ckpt.items()}
        self.model.load_state_dict(new_ckpt)
        self.model.to(self.device)
        self.model.eval()

    def get_score(self, img, flo):
        img = img[0].permute(1, 2, 0).cpu().numpy()
        flo = flo[0].permute(1, 2, 0).cpu().numpy()

        u = flo[:, :, 0]
        v = flo[:, :, 1]
        rad = np.sqrt(np.square(u) + np.square(v))

        h, w = rad.shape
        rad_flat = rad.flatten()
        cut_index = int(h * w * 0.05)

        max_rad = np.mean(abs(np.sort(-rad_flat))[:cut_index])

        return max_rad.item()

    def set_params(self, frame, count):
        scale = min(list(frame.shape)[-2:])
        self.params = {"thres": 6.0 * (scale / 256.0), "count_num": round(4 * (count / 16.0))}

    def compute_flow(self, image1, image2):
        with torch.no_grad():
            image1 = cv2.cvtColor(image1, cv2.COLOR_BGR2RGB)  # convert to rgb
            image1 = torch.from_numpy(image1.astype(np.uint8)).permute(2, 0, 1).float()
            image1 = image1[None].to(self.device)
            image2 = cv2.cvtColor(image2, cv2.COLOR_BGR2RGB)  # convert to rgb
            image2 = torch.from_numpy(image2.astype(np.uint8)).permute(2, 0, 1).float()
            image2 = image2[None].to(self.device)

            _, flow_up = self.model(image1, image2, iters=20, test_mode=True)
            vis_flow_image(image1, image2, flow_up)
            # del image1, image2, _
            return flow_up

    def infer(self, video_path):
        with torch.no_grad():
            if video_path.endswith('.mp4') or video_path.endswith('.avi'):
                frames = self.get_frames(video_path)
            elif os.path.isdir(video_path):
                frames = self.get_frames_from_img_folder(video_path)
            else:
                raise NotImplementedError
            self.set_params(frame=frames[0], count=len(frames))
            static_score = []
            for image1, image2 in zip(frames[:-1], frames[1:]):
                vimg1 = image1.clone()
                vimg2 = image2.clone()
                padder = InputPadder(image1.shape)
                image1, image2 = padder.pad(image1, image2)
                import time
                st_time = time.time()
                _, flow_up = self.model(image1, image2, iters=20, test_mode=True)
                ed_time = time.time() - st_time
                print("cost time {:.2f} ms".format(ed_time * 1000))
                # vis_flow_image(vimg1, vimg2, flow_up)

                # max_rad = self.get_score(image1, flow_up)
                # static_score.append(max_rad)
            whether_move = self.check_move(static_score)
            return whether_move

    def check_move(self, score_list):
        thres = self.params["thres"]
        count_num = self.params["count_num"]
        count = 0
        for score in score_list:
            if score > thres:
                count += 1
            if count >= count_num:
                return True
        return False

    def get_frames(self, video_path):
        frame_list = []
        video = cv2.VideoCapture(video_path)
        fps = video.get(cv2.CAP_PROP_FPS)  # get fps
        interval = round(fps / 8)
        while video.isOpened():
            success, frame = video.read()
            if success:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # convert to rgb
                frame = torch.from_numpy(frame.astype(np.uint8)).permute(2, 0, 1).float()
                frame = frame[None].to(self.device)
                frame_list.append(frame)
            else:
                break
        video.release()
        assert frame_list != []
        frame_list = self.extract_frame(frame_list, interval)
        return frame_list

    def extract_frame(self, frame_list, interval=1):
        extract = []
        for i in range(0, len(frame_list), interval):
            extract.append(frame_list[i])
        return extract

    def get_frames_from_img_folder(self, img_folder):
        exts = ['jpg', 'png', 'jpeg', 'bmp', 'tif',
                'tiff', 'JPG', 'PNG', 'JPEG', 'BMP',
                'TIF', 'TIFF']
        frame_list = []
        imgs = sorted([p for p in glob.glob(os.path.join(img_folder, "*")) if os.path.splitext(p)[1][1:] in exts])
        # imgs = sorted(glob.glob(os.path.join(img_folder, "*.png")))
        for img in imgs:
            frame = cv2.imread(img, cv2.IMREAD_COLOR)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = torch.from_numpy(frame.astype(np.uint8)).permute(2, 0, 1).float()
            frame = frame[None].to(self.device)
            frame_list.append(frame)
        assert frame_list != []
        return frame_list

def create_flow_model():
    fgs = {
        'model': '/home/robot/ai/il/resources/raft_model/models/raft-things.pth',
        'small': False,
        'mixed_precision': False,
        'alternate_corr': False
    }
    fgs = edict(fgs)
    dynamic = DynamicDegree(fgs, device=torch.device('cuda'))

    score_per_video = dynamic.infer("/home/robot/ai/dataset/real/videos/0.avi")

def flow_model():
    fgs = {
        'model': '/home/robot/ai/il/resources/raft_model/models/raft-things.pth',
        'small': False,
        'mixed_precision': False,
        'alternate_corr': False
    }
    fgs = edict(fgs)
    dynamic = DynamicDegree(fgs, device=torch.device('cuda'))
    return dynamic


def decompress_image(compressed_data):
    # 将压缩的字节数据转换为 numpy 数组
    np_data = np.frombuffer(compressed_data, np.uint8)

    # 使用 OpenCV 解压缩图像
    image = cv2.imdecode(np_data, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("无法解压缩图像数据")

    # 转换图像为 uint8 类型并返回
    image_uint8 = image.astype(np.uint8)

    return image_uint8


if __name__ == '__main__':
    # create_flow_model()

    fm = flow_model()

    datasets = [
        '/home/robot/ai/il/take_cup_zed/episodes_teach/episode_0.hdf5',
        '/home/robot/ai/il/take_cup_zed/episodes_teach/episode_1.hdf5'
    ]
    for dataset_path in datasets:
        with h5py.File(dataset_path, 'r+') as root:
            for cam_name in ['cam_head_left', 'cam_head_right']:
                decoded_image = root[f'/observations/images/{cam_name}']
                frames = []
                for frame in decoded_image:
                    frames.append(decompress_image(frame))

                flows = []
                # s_frames = frames[1:]+[frames[-1]]
                s_frames = [frames[-1]] * len(frames)
                for img1, img2 in zip(frames, s_frames):
                    flow_up = fm.compute_flow(img1, img2).cpu().numpy().astype(np.float16)
                    flows.append(flow_up)
                    # print(f"{flow_up.min()}, {flow_up.max()}")

                # flow_dataset_name = f'/observations/flows/{cam_name}'
                # flow_data = np.array(flows)
                # root.create_dataset(flow_dataset_name, data=flow_data)