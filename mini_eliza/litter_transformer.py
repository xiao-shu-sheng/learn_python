import torch
import torch.nn as nn
import math

# --- 占位符模块，将在后续小节中实现 ---
class PositionalEncoding(nn.Module):
  """
  位置编码模块
  使用正弦和余弦函数生成位置编码
  """
  def __init__(self, d_model, max_len=5000, dropout=0.1):
    super(PositionalEncoding, self).__init__()
    self.dropout = nn.Dropout(p=dropout)
    
    # 创建位置编码矩阵 [max_len, d_model]
    pe = torch.zeros(max_len, d_model)
    position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)  # [max_len, 1]
    
    # 计算除数项
    div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
    
    # 偶数索引使用sin，奇数索引使用cos
    pe[:, 0::2] = torch.sin(position * div_term)
    pe[:, 1::2] = torch.cos(position * div_term)
    
    # 添加batch维度并注册为buffer（不参与梯度更新）
    pe = pe.unsqueeze(0)  # [1, max_len, d_model]
    self.register_buffer('pe', pe)
    
  def forward(self, x):
    """
    Args:
        x: [batch_size, seq_len, d_model]
    Returns:
        [batch_size, seq_len, d_model]
    """
    # 添加位置编码
    x = x + self.pe[:, :x.size(1), :]
    return self.dropout(x)

class MultiHeadAttention(nn.Module):
  """
  多头自注意力模块
  让模型同时关注不同表示子空间的信息
  """
  def __init__(self, d_model=512, num_heads=8, dropout=0.1):
    super(MultiHeadAttention, self).__init__()
    assert d_model % num_heads == 0, "d_model必须能被num_heads整除"
    
    self.d_model = d_model
    self.num_heads = num_heads
    self.d_k = d_model // num_heads  # 每个头的维度
    
    # 定义线性变换层
    self.W_q = nn.Linear(d_model, d_model)
    self.W_k = nn.Linear(d_model, d_model)
    self.W_v = nn.Linear(d_model, d_model)
    self.W_o = nn.Linear(d_model, d_model)
    
    self.dropout = nn.Dropout(dropout)
  def scaled_dot_product_attention(self, Q, K, V, mask=None):
    """
    计算缩放点积注意力
    Args:
        Q: [batch_size, num_heads, seq_len, d_k]
        K: [batch_size, num_heads, seq_len, d_k]
        V: [batch_size, num_heads, seq_len, d_k]
        mask: [batch_size, 1, seq_len, seq_len] 或 [batch_size, seq_len, seq_len]
    Returns:
        output: [batch_size, num_heads, seq_len, d_k]
        attention_weights: [batch_size, num_heads, seq_len, seq_len]
    """
    # 计算注意力分数
    scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.d_k)
    
    # 应用mask（将mask位置设为很小的负数）
    if mask is not None:
      scores = scores.masked_fill(mask == 0, -1e9)
    
    # Softmax归一化
    attention_weights = torch.softmax(scores, dim=-1)
    attention_weights = self.dropout(attention_weights)
    
    # 加权求和
    output = torch.matmul(attention_weights, V)
    return output, attention_weights

  def split_heads(self, x):
    """
    将输入分割成多个头
    Args:
        x: [batch_size, seq_len, d_model]
    Returns:
        [batch_size, num_heads, seq_len, d_k]
    """
    batch_size, seq_len, d_model = x.size()
    return x.view(batch_size, seq_len, self.num_heads, self.d_k).transpose(1, 2)

  def combine_heads(self, x):
    """
    合并多个头
    Args:
        x: [batch_size, num_heads, seq_len, d_k]
    Returns:
        [batch_size, seq_len, d_model]
    """
    batch_size, _, seq_len, _ = x.size()
    return x.transpose(1, 2).contiguous().view(batch_size, seq_len, self.d_model)

  def forward(self, Q, K, V, mask=None):
    """
    Args:
        Q: [batch_size, seq_len, d_model]
        K: [batch_size, seq_len, d_model]
        V: [batch_size, seq_len, d_model]
        mask: [batch_size, seq_len, seq_len] 可选
    Returns:
        output: [batch_size, seq_len, d_model]
        attention_weights: [batch_size, num_heads, seq_len, seq_len]
    """
    # 1. 线性变换
    Q = self.W_q(Q)
    K = self.W_k(K)
    V = self.W_v(V)
    
    # 2. 分割成多个头
    Q = self.split_heads(Q)  # [batch, num_heads, seq_len, d_k]
    K = self.split_heads(K)
    V = self.split_heads(V)
    
    # 3. 计算注意力
    attn_output, attention_weights = self.scaled_dot_product_attention(Q, K, V, mask)
    
    # 4. 合并多个头
    concat_output = self.combine_heads(attn_output)  # [batch, seq_len, d_model]
    
    # 5. 最终线性变换
    output = self.W_o(concat_output)
    
    return output

class PositionwiseFeedForward(nn.Module):
  """
  前馈神经网络模块
  对每个位置独立应用非线性变换（通常是两层全连接）
  """
  def __init__(self, d_model, d_ff, dropout=0.1):
    super(PositionwiseFeedForward, self).__init__()
    self.linear1 = nn.Linear(d_model, d_ff)
    self.linear2 = nn.Linear(d_ff, d_model)
    self.dropout = nn.Dropout(dropout)
    self.activation = nn.ReLU()

  def forward(self, x):
    """
    Args:
        x: [batch_size, seq_len, d_model]
    Returns:
        [batch_size, seq_len, d_model]
    """
    # 第一层线性变换 + ReLU激活
    x = self.linear1(x)
    x = self.activation(x)
    x = self.dropout(x)
    
    # 第二层线性变换
    x = self.linear2(x)
    
    return x

# --- 主模块：Transformer编码器层 ---
class EncoderLayer(nn.Module):
  """
  Transformer编码器层
  """
  def __init__(self, d_model, num_heads, d_ff, dropout):
    super(EncoderLayer, self).__init__()
    # 传入正确的参数
    self.self_attn = MultiHeadAttention(d_model, num_heads, dropout)
    self.feed_forward = PositionwiseFeedForward(d_model, d_ff, dropout)
    self.norm1 = nn.LayerNorm(d_model)
    self.norm2 = nn.LayerNorm(d_model)
    self.dropout = nn.Dropout(dropout)

  def forward(self, x, mask):
    # 残差连接与层归一化将在 3.1.2.4 节中详细解释
    # 1. 多头自注意力 
    # 第一子层：自注意力 + 残差连接 + 层归一化
    attn_output = self.self_attn(x, x, x, mask)
    x = self.norm1(x + self.dropout(attn_output))  # 残差连接和层归一化

    # 前馈神经网络子层
    # 第二子层：前馈网络 + 残差连接 + 层归一化
    ff_output = self.feed_forward(x)
    x = self.norm2(x + self.dropout(ff_output))  # 残差连接和层归一化

    return x

# --- 解码器核心层 ---
class DecoderLayer(nn.Module):
  def __init__(self, d_model, num_heads, d_ff, dropout):
    super(DecoderLayer, self).__init__()
    # 传入正确的参数
    self.self_attn = MultiHeadAttention(d_model, num_heads, dropout)
    self.cross_attn = MultiHeadAttention(d_model, num_heads, dropout)
    self.feed_forward = PositionwiseFeedForward(d_model, d_ff, dropout)
    self.norm1 = nn.LayerNorm(d_model)
    self.norm2 = nn.LayerNorm(d_model)
    self.norm3 = nn.LayerNorm(d_model)
    self.dropout = nn.Dropout(dropout)

  def forward(self, x, encoder_output, src_mask, tgt_mask):
    # 1. 掩码多头自注意力（对自己）
    attn_output = self.self_attn(x, x, x, tgt_mask)
    x = self.norm1(x + self.dropout(attn_output))  # 残差连接和层归一化

    # 2. 交叉注意力（对编码器输出）
    cross_attn_output = self.cross_attn(x, encoder_output, encoder_output, src_mask)
    x = self.norm2(x + self.dropout(cross_attn_output))  # 残差连接和层归一化

    # 3. 前馈神经网络子层
    ff_output = self.feed_forward(x)
    x = self.norm3(x + self.dropout(ff_output))  # 残差连接和层归一化

    return x

class TransformerEncoder(nn.Module):
  """完整的Transformer编码器"""
  def __init__(self, vocab_size, d_model, num_heads, num_layers, d_ff, max_len, dropout):
    super(TransformerEncoder, self).__init__()
    self.embedding = nn.Embedding(vocab_size, d_model)
    self.positional_encoding = PositionalEncoding(d_model, max_len, dropout)
    self.layers = nn.ModuleList([
        EncoderLayer(d_model, num_heads, d_ff, dropout)
        for _ in range(num_layers)
    ])
    self.dropout = nn.Dropout(dropout)
      
  def forward(self, x, mask=None):
    # 1. 词嵌入 + 位置编码
    x = self.embedding(x)
    x = self.positional_encoding(x)
    
    # 2. 通过多个编码器层
    for layer in self.layers:
        x = layer(x, mask)
    
    return x


# 参数配置
d_model = 512
num_heads = 8
d_ff = 2048
num_layers = 6
max_len = 100
dropout = 0.1
vocab_size = 10000

# 创建编码器
encoder = TransformerEncoder(vocab_size, d_model, num_heads, num_layers, d_ff, max_len, dropout)

# 测试数据
batch_size = 2
seq_len = 20
src = torch.randint(0, vocab_size, (batch_size, seq_len))
src_mask = (src != 0).unsqueeze(1).unsqueeze(2)  # padding mask

# 前向传播
output = encoder(src, src_mask)
print(f"输出形状: {output.shape}")  # [2, 20, 512]