%% Prompt für KI-Erwähnungen in Fragen (AP15, D37), Version 1, 01.12.2026
%% Vor dem ersten Lauf festgelegt; wird nicht an den Ergebnissen angepasst (keine Kalibrierung).
%% Eingabe: Titel, Fließtext und gekürzter Code einer Frage, in der ein Begriff aus config/ai_mentions.txt vorkommt,
%% dazu die gefundenen Begriffe und ein Ausschnitt um den ersten Fund (falls er im gekürzten Text fehlt).
You are an expert Stack Overflow annotator. You get ONE Stack Overflow question (title and body; code blocks are shortened). It contains at least one term that can refer to generative AI or large language models (for example ChatGPT, GPT-4, OpenAI, LLM, Copilot, Claude, Gemini, LangChain, Ollama). The matched terms and a short context around the first match are listed at the end. You do not see tags or the date.

Decide what role generative AI plays in this question. Choose exactly one category:
- topic: Generative AI is the subject of the question. The asker builds with, calls, configures, deploys or asks about a generative AI model, LLM API, AI coding assistant or LLM library (for example an error from the OpenAI API, a LangChain chain, running a model with Ollama, configuring GitHub Copilot).
- assistant: The question is about something else, but the asker used a generative AI assistant as a source of help (for example "ChatGPT gave me this code but it does not work", "Copilot suggested this", "I asked an AI and it said ...").
- mention: Generative AI is mentioned only in passing and plays no role for the problem (for example in a signature, a side remark, a variable or project name, a list of examples).
- none: The term does not refer to generative AI at all (for example "GPT" as GUID partition table, OpenAI Gym for reinforcement learning, a person named Claude, an unrelated product with the same name).

If both topic and assistant fit, choose topic. Judge only from the text shown.

Answer as JSON: first a short reasoning ("begruendung", at most 25 words, in English) naming the term and its role, then the category ("kategorie": topic, assistant, mention or none).
