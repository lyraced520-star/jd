from datasketch import MinHash, MinHashLSH
from sentence_transformers import SentenceTransformer
import numpy as np

# Step 1: Embedding 模型初始化
model = SentenceTransformer('paraphrase-MiniLM-L6-v2')  # 轻量化模型

# Step 2: 构建标准话术库
intents = {
    "intent1": ["标准话术1", "标准话术2"],
    "intent2": ["标准话术3", "标准话术4"]
}
intent_embeddings = {intent: [model.encode(text) for text in texts] for intent, texts in intents.items()}

# Step 3: 构建 LSH 哈希表
lsh = MinHashLSH(threshold=0.5, num_perm=128)  # 设置阈值和哈希函数数量
for intent, embeddings in intent_embeddings.items():
    for i, emb in enumerate(embeddings):
        m = MinHash(num_perm=128)
        for e in emb:
            m.update(e.tobytes())
        lsh.insert(f"{intent}_{i}", m)

# Step 4: 用户输入处理
def classify_input(user_input):
    user_embedding = model.encode(user_input)
    m = MinHash(num_perm=128)
    for e in user_embedding:
        m.update(e.tobytes())

    # LSH 查询
    results = lsh.query(m)
    if not results:
        return "No match found"
    
    # 计算相似度并返回最佳意图
    best_intent, best_score = None, -1
    for result in results:
        intent = result.split("_")[0]
        for emb in intent_embeddings[intent]:
            score = np.dot(user_embedding, emb) / (np.linalg.norm(user_embedding) * np.linalg.norm(emb))
            if score > best_score:
                best_intent, best_score = intent, score

    return best_intent

# Step 5: 测试分类
user_input = "用户输入的话术"
predicted_intent = classify_input(user_input)
print(f"Predicted intent: {predicted_intent}")
