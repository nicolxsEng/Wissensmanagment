from sov.ai_mentions import find_terms


def test_finds_unambiguous_terms():
    assert find_terms("ChatGPT gave me this code") == ["chatgpt"]
    assert find_terms("Error with GPT-4o-mini via the OpenAI API") == ["gpt-4o-mini", "openai"]
    assert find_terms("using LangChain with Ollama") == ["langchain", "ollama"]
    assert find_terms("Problem with LLMs") == ["llms"]


def test_ignores_ambiguous_terms():
    assert find_terms("Convert MBR to GPT partition table") == []
    assert find_terms("OpenAI Gym CartPole environment") == []
    assert find_terms("Gemini protocol server; my friend Claude; game AI pathfinding") == []
    assert find_terms("Microsoft Copilot Studio", "llama farm") == []


def test_word_boundaries():
    assert find_terms("myllmhelper", "chatgpty") == []
    assert find_terms(None, "", "see llama.cpp") == ["llama.cpp"]
