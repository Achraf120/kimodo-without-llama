# How it works

Kimodo starts with random noise and cleans it in 100 steps until it is a human motion. Two things guide every step:

1. **The text**, as 4096 numbers. Normally Llama 3 makes them.
2. **Constraints**: key poses, hands and feet, or a path. They go in directly, without a language model.

If the prompt is empty, Kimodo's own code sets the 4096 numbers to zero (`_generate` in `kimodo/model/kimodo_model.py`). But it still loads Llama before that. Its loader takes another text part instead, so we give it one that only returns zeros:

```python
class NoText(torch.nn.Module):
    def forward(self, texts):
        return torch.zeros(len(texts), 1, 4096), [1] * len(texts)

model = load_model("Kimodo-SOMA-RP-v1.2", device="cuda", text_encoder=NoText())
```

Llama is then never loaded or downloaded, and NVIDIA's code stays unchanged.

## What was measured

v1.2 on an RTX 2070, 100 steps:

| Clip | Length | Time | Feet slide |
|---|---|---|---|
| Nothing given | 4 s | 8 s | 0.08 m/s |
| Key poses | 5 s | 9 s | 0.18 m/s |
| Same key poses + text (NVIDIA's example) | 5 s | | 0.05 m/s |
| Only a path | 10 s | 15 s | 0.50 m/s |
| Same path + text (NVIDIA's example) | 10 s | | 0.11 m/s |
| Walk, jump, tired (32 key poses) | 10 s | 14 s | 0.29 m/s |

At most 1.25 GB of graphics memory was used. NVIDIA's examples are finished files that come with Kimodo. We did not make them, and Llama was not used here. They may have been cleaned afterwards; our clips were not. These are single runs on one computer and no benchmark.

### v1.1 and v1.2

The same scripts with both versions, without Llama:

| | v1.1 | v1.2 |
|---|---|---|
| Walk, jump, tired: distance from the key poses, mean of 4 tries | 14.3 cm | **7.2 cm** |
| Walk, jump, tired: feet slide, mean of 4 tries | 0.33 m/s | 0.31 m/s |
| Key poses: feet slide, 1 try | 0.16 m/s | 0.18 m/s |
| Only a path: feet slide, 1 try | 0.61 m/s | 0.50 m/s |

## What is lost without Llama

The words of the prompt do nothing. Style itself is **not** lost: the agent puts it into the poses. The scene `walk_jump_tired` shows this. Its second walk uses the legs of a normal walk, but slower, with a bent back and a hanging head, and it looks tired. Other styles, such as "careful" or "angry", can be tried in the same way. So far we have only tested "tired".

What you do lose are natural details that nobody put into the poses. If you have access to Llama, text and key poses together should give the best result.
