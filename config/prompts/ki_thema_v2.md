%% Prompt für KI-Themen im Themenmodell (D43), Version 2, 04.12.2026
%% Neu gegenüber Version 1 (D37): drei Klassen statt zwei, damit sichtbar wird, seit wann KI überhaupt ein Thema ist (klassisches maschinelles Lernen seit 2015) und seit wann generative KI. Eingabe: Name, Schlüsselwörter und 5 typische Fragetitel (die Namen aus D43 sind breiter als in D37).
%% Vor dem Hauptlauf (AP26) festgelegt; wird nicht an den Ergebnissen angepasst.
You classify a topic that a topic model found in Stack Overflow questions. You get the topic's name, its keywords and five typical question titles.

Answer "genai" if the topic is about generative AI or large language models: AI chat assistants and coding assistants (e.g. ChatGPT, GitHub Copilot, Claude, Gemini), LLM APIs (e.g. OpenAI API), running or fine-tuning language models (e.g. Ollama, Hugging Face Transformers), or libraries for LLM applications (e.g. LangChain, LlamaIndex, retrieval-augmented generation).

Answer "ml" if the topic is about other machine learning or artificial intelligence: training or using models with libraries such as scikit-learn, TensorFlow, Keras or PyTorch, neural networks, computer vision or image classification, speech recognition, classic natural language processing without large language models, reinforcement learning.

Answer "none" for everything else, including general data analysis and statistics without model training, and game AI such as pathfinding.

Answer as JSON: first a short reasoning ("begruendung", one sentence, in English), then the answer ("kategorie": "genai", "ml" or "none").
