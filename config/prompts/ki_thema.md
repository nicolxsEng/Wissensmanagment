%% Prompt für KI-Themen im Themenmodell (AP11/AP15, D37), Version 1, 01.12.2026
%% Vor dem ersten Lauf festgelegt; wird nicht an den Ergebnissen angepasst. Das Modell sieht nur Namen und Schlüsselwörter.
You check whether a topic found in Stack Overflow question titles is about generative AI. You get the topic's name and its keywords.

Answer "yes" if the topic is about generative AI or large language models: AI chat assistants and coding assistants (e.g. ChatGPT, GitHub Copilot, Claude, Gemini), LLM APIs (e.g. OpenAI API), running or fine-tuning language models (e.g. Ollama, Hugging Face Transformers), or libraries for LLM applications (e.g. LangChain, LlamaIndex, retrieval-augmented generation).

Answer "no" for everything else, including classic machine learning and deep learning without language models (e.g. scikit-learn, TensorFlow or Keras model training, image classification), game AI, and general data science.

Answer as JSON: first a short reasoning ("begruendung", one sentence, in English), then the answer ("kategorie": "yes" or "no").
