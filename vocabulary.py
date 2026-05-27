"""Vocabulary data and spaced repetition algorithm for AI/ML English learning."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import Word, WordReview


# AI/ML专业词汇库 - 按类别组织
AI_VOCABULARY = {
    "Machine Learning": [
        {"english": "supervised learning", "chinese": "监督学习", "example": "Supervised learning requires labeled training data."},
        {"english": "unsupervised learning", "chinese": "无监督学习", "example": "Unsupervised learning discovers hidden patterns in data."},
        {"english": "reinforcement learning", "chinese": "强化学习", "example": "Reinforcement learning uses rewards to train agents."},
        {"english": "overfitting", "chinese": "过拟合", "example": "Overfitting occurs when a model learns noise in training data."},
        {"english": "underfitting", "chinese": "欠拟合", "example": "Underfitting happens when a model is too simple."},
        {"english": "regularization", "chinese": "正则化", "example": "Regularization prevents overfitting by adding constraints."},
        {"english": "cross-validation", "chinese": "交叉验证", "example": "Cross-validation helps evaluate model generalization."},
        {"english": "gradient descent", "chinese": "梯度下降", "example": "Gradient descent optimizes the loss function iteratively."},
        {"english": "learning rate", "chinese": "学习率", "example": "The learning rate controls the step size of optimization."},
        {"english": "batch size", "chinese": "批大小", "example": "Batch size affects training speed and memory usage."},
        {"english": "epoch", "chinese": "轮次/迭代", "example": "The model was trained for 100 epochs."},
        {"english": "hyperparameter", "chinese": "超参数", "example": "Hyperparameters are set before training begins."},
        {"english": "feature extraction", "chinese": "特征提取", "example": "Feature extraction reduces dimensionality."},
        {"english": "dimensionality reduction", "chinese": "降维", "example": "Dimensionality reduction simplifies complex datasets."},
        {"english": "ensemble method", "chinese": "集成方法", "example": "Ensemble methods combine multiple models for better performance."},
    ],
    "Deep Learning": [
        {"english": "neural network", "chinese": "神经网络", "example": "Neural networks mimic the human brain structure."},
        {"english": "convolutional neural network (CNN)", "chinese": "卷积神经网络", "example": "CNNs excel at image recognition tasks."},
        {"english": "recurrent neural network (RNN)", "chinese": "循环神经网络", "example": "RNNs process sequential data effectively."},
        {"english": "transformer", "chinese": "变换器/Transformer", "example": "The transformer architecture revolutionized NLP."},
        {"english": "attention mechanism", "chinese": "注意力机制", "example": "Attention mechanisms focus on relevant parts of input."},
        {"english": "backpropagation", "chinese": "反向传播", "example": "Backpropagation calculates gradients for weight updates."},
        {"english": "activation function", "chinese": "激活函数", "example": "ReLU is a commonly used activation function."},
        {"english": "dropout", "chinese": "随机失活/Dropout", "example": "Dropout prevents overfitting by randomly disabling neurons."},
        {"english": "batch normalization", "chinese": "批归一化", "example": "Batch normalization stabilizes training."},
        {"english": "residual connection", "chinese": "残差连接", "example": "Residual connections help train very deep networks."},
        {"english": "embedding", "chinese": "嵌入/向量表示", "example": "Word embeddings capture semantic relationships."},
        {"english": "pre-training", "chinese": "预训练", "example": "Pre-training on large datasets improves model performance."},
        {"english": "loss function", "chinese": "损失函数", "example": "The loss function measures prediction errors."},
        {"english": "optimizer", "chinese": "优化器", "example": "Adam is a popular optimizer for deep learning."},
    ],
    "NLP": [
        {"english": "tokenization", "chinese": "分词/标记化", "example": "Tokenization splits text into individual tokens."},
        {"english": "word embedding", "chinese": "词嵌入", "example": "Word embeddings represent words as dense vectors."},
        {"english": "language model", "chinese": "语言模型", "example": "Language models predict the next word in a sequence."},
        {"english": "sentiment analysis", "chinese": "情感分析", "example": "Sentiment analysis determines the emotional tone of text."},
        {"english": "named entity recognition (NER)", "chinese": "命名实体识别", "example": "NER identifies entities like names and locations."},
        {"english": "machine translation", "chinese": "机器翻译", "example": "Machine translation converts text between languages."},
        {"english": "text generation", "chinese": "文本生成", "example": "Text generation creates coherent written content."},
        {"english": "prompt engineering", "chinese": "提示工程", "example": "Prompt engineering designs effective inputs for LLMs."},
        {"english": "fine-tuning", "chinese": "微调", "example": "Fine-tuning adapts models to specific domains."},
        {"english": "zero-shot learning", "chinese": "零样本学习", "example": "Zero-shot learning handles unseen categories."},
        {"english": "few-shot learning", "chinese": "少样本学习", "example": "Few-shot learning learns from minimal examples."},
        {"english": "in-context learning", "chinese": "上下文学习", "example": "In-context learning uses examples in the prompt."},
        {"english": "chain-of-thought", "chinese": "思维链", "example": "Chain-of-thought prompting improves reasoning."},
        {"english": "hallucination", "chinese": "幻觉", "example": "LLM hallucination generates false information."},
        {"english": "grounding", "chinese": "基于事实/接地", "example": "Grounding ensures outputs are factually accurate."},
    ],
    "Large Language Models": [
        {"english": "large language model (LLM)", "chinese": "大语言模型", "example": "LLMs are trained on massive text datasets."},
        {"english": "transformer", "chinese": "Transformer", "example": "The transformer is the foundation of modern LLMs."},
        {"english": "self-attention", "chinese": "自注意力", "example": "Self-attention captures relationships within a sequence."},
        {"english": "multi-head attention", "chinese": "多头注意力", "example": "Multi-head attention processes information in parallel."},
        {"english": "positional encoding", "chinese": "位置编码", "example": "Positional encoding adds sequence order information."},
        {"english": "autoregressive", "chinese": "自回归", "example": "Autoregressive models generate tokens sequentially."},
        {"english": "masked language model", "chinese": "掩码语言模型", "example": "BERT uses masked language model pre-training."},
        {"english": "next token prediction", "chinese": "下一个词预测", "example": "Next token prediction is the core LLM training objective."},
        {"english": "scaling law", "chinese": "缩放定律", "example": "Scaling laws describe how performance improves with size."},
        {"english": "emergent ability", "chinese": "涌现能力", "example": "Emergent abilities appear as models scale up."},
        {"english": "in-context learning", "chinese": "上下文学习", "example": "In-context learning enables few-shot task adaptation."},
        {"english": "instruction tuning", "chinese": "指令微调", "example": "Instruction tuning aligns models with user intent."},
        {"english": "RLHF", "chinese": "基于人类反馈的强化学习", "example": "RLHF improves model outputs using human preferences."},
        {"english": "alignment", "chinese": "对齐", "example": "Alignment ensures models behave as intended."},
        {"english": "safety tuning", "chinese": "安全调优", "example": "Safety tuning reduces harmful model outputs."},
    ],
    "Computer Vision": [
        {"english": "image classification", "chinese": "图像分类", "example": "Image classification assigns labels to images."},
        {"english": "object detection", "chinese": "目标检测", "example": "Object detection locates and identifies objects."},
        {"english": "semantic segmentation", "chinese": "语义分割", "example": "Semantic segmentation labels each pixel in an image."},
        {"english": "feature map", "chinese": "特征图", "example": "Feature maps represent learned visual patterns."},
        {"english": "pooling", "chinese": "池化", "example": "Pooling reduces spatial dimensions."},
        {"english": "data augmentation", "chinese": "数据增强", "example": "Data augmentation increases training data variety."},
        {"english": "transfer learning", "chinese": "迁移学习", "example": "Transfer learning leverages pre-trained models."},
        {"english": "generative adversarial network (GAN)", "chinese": "生成对抗网络", "example": "GANs generate realistic synthetic images."},
        {"english": "diffusion model", "chinese": "扩散模型", "example": "Diffusion models generate images through iterative denoising."},
        {"english": "vision transformer (ViT)", "chinese": "视觉Transformer", "example": "ViT applies transformers to image understanding."},
    ],
    "Core Concepts": [
        {"english": "artificial intelligence (AI)", "chinese": "人工智能", "example": "AI aims to create intelligent machines."},
        {"english": "machine learning (ML)", "chinese": "机器学习", "example": "ML enables computers to learn from data."},
        {"english": "deep learning", "chinese": "深度学习", "example": "Deep learning uses multi-layer neural networks."},
        {"english": "model", "chinese": "模型", "example": "The model learns patterns from training data."},
        {"english": "training", "chinese": "训练", "example": "Training adjusts model parameters to minimize errors."},
        {"english": "inference", "chinese": "推理", "example": "Inference is the process of making predictions."},
        {"english": "parameter", "chinese": "参数", "example": "Parameters are learned during training."},
        {"english": "dataset", "chinese": "数据集", "example": "A dataset contains training examples."},
        {"english": "benchmark", "chinese": "基准测试", "example": "Benchmarks evaluate model performance."},
        {"english": "state-of-the-art (SOTA)", "chinese": "最先进的", "example": "This model achieves SOTA results on the benchmark."},
        {"english": "ablation study", "chinese": "消融实验", "example": "Ablation studies analyze component contributions."},
        {"english": "baseline", "chinese": "基线", "example": "Baselines provide comparison points for new methods."},
        {"english": "evaluation metric", "chinese": "评估指标", "example": "Accuracy and F1-score are common evaluation metrics."},
        {"english": "computational cost", "chinese": "计算成本", "example": "Training large models has high computational cost."},
    ],
}


# SM-2 间隔重复算法
class SpacedRepetition:
    """Implementation of the SM-2 spaced repetition algorithm."""

    @staticmethod
    def calculate_next_review(
        quality: int,  # 0-5 rating
        repetitions: int,
        ease_factor: float,
        interval: int
    ) -> tuple[int, float, int]:
        """
        Calculate next review parameters using SM-2 algorithm.

        Args:
            quality: Rating 0-5 (0=complete blackout, 5=perfect response)
            repetitions: Number of successful repetitions
            ease_factor: Current ease factor (>= 1.3)
            interval: Current interval in days

        Returns:
            Tuple of (new_interval, new_ease_factor, new_repetitions)
        """
        if quality >= 3:  # Correct response
            if repetitions == 0:
                new_interval = 1
            elif repetitions == 1:
                new_interval = 6
            else:
                new_interval = int(interval * ease_factor)

            new_repetitions = repetitions + 1
        else:  # Incorrect response
            new_repetitions = 0
            new_interval = 1

        # Update ease factor
        new_ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        new_ease_factor = max(1.3, new_ease_factor)

        return new_interval, new_ease_factor, new_repetitions

    @staticmethod
    def get_due_words(db: Session, limit: int = 20) -> list[Word]:
        """Get words that are due for review."""
        now = datetime.utcnow()
        reviews = (
            db.query(WordReview)
            .filter(WordReview.next_review <= now)
            .order_by(WordReview.next_review)
            .limit(limit)
            .all()
        )
        return [review.word for review in reviews]

    @staticmethod
    def update_review(
        db: Session,
        word_id: int,
        quality: int
    ) -> WordReview:
        """Update a word review after user rates their recall."""
        review = db.query(WordReview).filter(WordReview.word_id == word_id).first()

        if not review:
            review = WordReview(word_id=word_id)
            db.add(review)

        new_interval, new_ease_factor, new_repetitions = SpacedRepetition.calculate_next_review(
            quality=quality,
            repetitions=review.repetitions,
            ease_factor=review.ease_factor,
            interval=review.interval
        )

        review.interval = new_interval
        review.ease_factor = new_ease_factor
        review.repetitions = new_repetitions
        review.next_review = datetime.utcnow() + timedelta(days=new_interval)
        review.last_review = datetime.utcnow()
        review.is_learning = new_repetitions < 3

        db.commit()
        return review


def init_vocabulary(db: Session):
    """Initialize vocabulary database with AI/ML terms."""
    existing_count = db.query(Word).count()
    if existing_count > 0:
        return  # Already initialized

    added_words = set()
    for category, words in AI_VOCABULARY.items():
        for word_data in words:
            if word_data["english"] in added_words:
                continue
            word = Word(
                english=word_data["english"],
                chinese=word_data["chinese"],
                category=category,
                example_sentence=word_data.get("example"),
                difficulty=1
            )
            db.add(word)
            added_words.add(word_data["english"])

    db.commit()


def get_word_statistics(db: Session) -> dict:
    """Get learning statistics."""
    total_words = db.query(Word).count()
    reviewed_words = db.query(WordReview).count()
    mastered_words = db.query(WordReview).filter(WordReview.repetitions >= 5).count()
    learning_words = db.query(WordReview).filter(WordReview.is_learning == True).count()

    return {
        "total_words": total_words,
        "reviewed_words": reviewed_words,
        "mastered_words": mastered_words,
        "learning_words": learning_words,
        "progress_percentage": round(mastered_words / total_words * 100, 1) if total_words > 0 else 0
    }
