# How Large Language Models (LLMs) Work: A Visual & Practical Guide

A Large Language Model (LLM) is essentially a **next-token prediction engine**. Rather than planning an entire paragraph in advance, it converts your text into numbers, predicts the single most likely next word-piece (**token**), appends it to the input, and repeats that loop until it decides the answer is complete.

---

## 1. Visual Architecture: The Token Generation Loop

### Animated Step-by-Step Loop
![LLM Autoregressive Token Generation Loop](./llm_token_loop.gif)

### Architecture Overview
![LLM Token Generation Architecture Diagram](./llm_architecture.png)

### Logic Flowchart
```mermaid
flowchart TD
    A[User Prompt: 'Coffee is'] --> B[Tokenizer: Split text into Token IDs]
    B --> C[Transformer & Attention: Weigh context of all tokens]
    C --> D[Probability Distribution: Score every token in vocabulary]
    D --> E{Decoding Picker: Temperature / Top-p}
    E --> F[Append Winning Token: e.g., 'hot']
    F --> G{Stop Condition Met?}
    G -- No (Feed sequence back in) --> C
    G -- Yes ([STOP] token or max_tokens) --> H[Detokenizer: Convert IDs back to readable text]
```

---

## 2. Step-by-Step Example: Completing `"Coffee is"`

Imagine sending the prompt **`"Coffee is"`** to an LLM:

1. **Tokenization (Text → Numbers):**
   The tokenizer breaks the prompt into chunks (words, subwords, or punctuation) and maps them to vocabulary IDs, such as `[14820, 318]`.
2. **Loop 1 (Predicting the 1st output token):**
   * The model evaluates `"Coffee is"` and assigns probabilities to all possible next tokens (e.g., `"hot"` = 65%, `"ready"` = 20%, `"purple"` = 0.01%).
   * The decoding picker selects **`"hot"`** and appends it to the sequence.
3. **Loop 2 (Predicting the 2nd output token):**
   * The model now reads **`"Coffee is hot"`** as its new input.
   * It predicts **`"."`** (80% probability) and appends it.
4. **Loop 3 (Stopping):**
   * Reading **`"Coffee is hot."`**, the model sees a finished thought and predicts a special **`[STOP]`** (End-of-Sequence) token.
   * The loop exits and returns **`"Coffee is hot."`** to you.

---

## 3. What Controls Token Generation?

Every token generated is shaped by **five core factors**:

| **Factor** | **What It Does** | **Practical Impact** |
| :--- | :--- | :--- |
| **1. Prompt & Context** | Provides the initial tokens and instructions. | Clear examples and formatting rules sharply narrow down the model's next-token guesses. |
| **2. Model Weights & Training** | Encodes patterns learned from training data. | Larger/newer models make smarter predictions; smaller models generate tokens faster and cheaper. |
| **3. Decoding Settings** | Controls how the next token is picked from probabilities. | **Low `temperature` (`0.0`)** = consistent, factual.<br>**High `temperature` (`0.8+`)** = creative, varied.<br>**`top_p`** = cuts off low-probability "weird" tokens. |
| **4. Limits & Stop Rules** | Enforces boundaries on generation length. | **`max_tokens`** sets a hard ceiling; **`context window`** caps total input + output memory. |
| **5. Hardware & Serving** | Determines compute speed (GPUs, quantization, batching). | Directly controls **Tokens Per Second (TPS)** and **Time to First Token (TTFT)**. |

---

## 4. Key Mental Models & Insights

* **Autoregressive = No "Look-Ahead":**
  An LLM cannot go back and edit a bad word it already wrote. Because each token depends strictly on the tokens before it, a single wrong word early in a response can steer the rest of the answer off track.
* **Why Context Gets Expensive (KV Cache & Attention):**
  In every loop, the model must compare the newest token against *all* previous tokens (Self-Attention). Longer prompts and longer conversations require more memory and compute per step.
* **"Thinking" Models Use the Same Loop:**
  Reasoning models generate hidden internal "thinking" tokens before writing your visible answer. Those tokens run through the exact same loop—meaning they count toward your `max_tokens` limit, latency, and API cost.
* **Hallucinations Are Just High-Probability Guesses:**
  The model does not look up facts in a database during generation. If it doesn't know an answer, it still picks the most statistically plausible-sounding next token.

---

## 5. Running Controlled LLM Experiments

When testing prompts, models, or scripts, treat token generation like a lab experiment:

1. **Freeze your test inputs:** Run the exact same prompts across tests so differences come from your settings, not changing inputs.
2. **Change one variable at a time:** Test `temperature=0.0` vs. `temperature=0.7`, or compare two models on the exact same prompt.
3. **Watch for silent cutoffs:** If `max_tokens` is set too low (especially with reasoning models), the model may spend all its tokens "thinking" and return an empty or cut-off answer.
4. **Log the four core metrics:**
   * **Input / Output / Reasoning Tokens** (cost & budget)
   * **TTFT (Time to First Token)** (perceived responsiveness)
   * **Total Latency / Tokens Per Second** (throughput)
   * **Task Accuracy** (did it follow instructions?)

### Companion Benchmark Script
Run [`llm_experiment.py`](./llm_experiment.py) to test these settings live against Groq, OpenAI, or local Ollama models and inspect token counts, latency, and `finish_reason` (`stop` vs. `length`).
