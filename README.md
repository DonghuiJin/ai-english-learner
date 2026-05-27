# AI English Learner

AI/ML 专业英语词汇学习系统 - 帮助你提升阅读人工智能论文的能力

## 功能特点

- **系统化词汇库**: 涵盖机器学习、深度学习、NLP、大模型、计算机视觉等领域的专业词汇
- **记忆曲线复习**: 基于艾宾浩斯遗忘曲线的间隔重复算法，科学安排复习时间
- **Arxiv论文集成**: 从arxiv获取最新AI/ML论文，自动提取专业术语
- **学习进度追踪**: 可视化展示学习进度和掌握程度

## 快速开始

### 1. 安装依赖

```bash
cd ai-english-learner
pip install -r requirements.txt
```

### 2. 启动服务

```bash
python main.py
```

服务将在 http://localhost:8000 启动

### 3. 访问应用

打开浏览器访问 http://localhost:8000

## 项目结构

```
ai-english-learner/
├── main.py              # FastAPI 主应用
├── models.py            # 数据库模型
├── vocabulary.py        # 词汇库和记忆曲线算法
├── arxiv_service.py     # Arxiv API 集成
├── requirements.txt     # Python 依赖
├── README.md           # 项目说明
├── data/               # 数据库文件目录
├── templates/          # HTML 模板
│   ├── base.html       # 基础模板
│   ├── index.html      # 首页
│   ├── learn.html      # 学习页面
│   ├── review.html     # 复习页面
│   ├── papers.html     # 论文页面
│   └── vocabulary.html # 词汇库页面
└── static/             # 静态文件
```

## 使用说明

### 学习新词

1. 点击「学习新词」进入学习页面
2. 点击卡片查看中文释义和例句
3. 点击「加入学习」将词汇添加到复习列表

### 复习词汇

1. 点击「复习词汇」进入复习页面
2. 看到英文单词后，尝试回忆中文意思
3. 点击「显示答案」查看正确释义
4. 根据记忆程度评分（0-5分）
   - 0-2: 记忆模糊，会很快再次复习
   - 3-5: 记忆清晰，间隔逐渐延长

### 浏览论文

1. 点击「论文」进入论文页面
2. 选择分类（AI/NLP/ML）获取最新论文
3. 点击「提取术语」查看论文中的专业词汇

### 词汇库

1. 点击「词库」浏览所有词汇
2. 按类别筛选（机器学习、深度学习、NLP等）
3. 支持搜索功能
4. 可导出为CSV文件

## 记忆曲线算法

本系统使用 SM-2 间隔重复算法：

- **评分 0-2**: 重新学习，1天后复习
- **评分 3**: 间隔 = 当前间隔 × 易度因子
- **评分 4-5**: 间隔更长，逐渐延长复习周期

易度因子根据每次评分动态调整，确保复习频率符合个人记忆能力。

## 技术栈

- **后端**: Python + FastAPI
- **数据库**: SQLite + SQLAlchemy
- **前端**: Bootstrap 5 + JavaScript
- **API**: Arxiv API (论文获取)

## 扩展建议

1. **添加更多词汇**: 在 `vocabulary.py` 的 `AI_VOCABULARY` 字典中添加新词汇
2. **自定义分类**: 修改 `Word` 模型的 `category` 字段
3. **添加发音**: 集成语音合成 API
4. **移动端支持**: 使用 PWA 技术添加离线支持
