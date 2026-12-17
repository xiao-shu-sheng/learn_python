import numpy as np

# əmˈbedɪŋz
embeddings = {
  "king": np.array([0.9, 0.8]),
  "queen": np.array([0.9, 0.2]),
  "man": np.array([0.7, 0.9]),
  "woman": np.array([0.7, 0.3]),
}

def cosine_similarity(vec1, vec2):
  """
  计算两个向量之间的余弦相似度
  """
  dot_product = np.dot(vec1, vec2)
  norm_product = np.linalg.norm(vec1) * np.linalg.norm(vec2)

  return dot_product / norm_product if norm_product != 0 else 0.0

# king - man + woman
result_vector = embeddings["king"] - embeddings["man"] + embeddings["woman"]
print("Resulting vector:", result_vector)