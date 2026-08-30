# utils/debug_extract.py
import json
import os

jsonl_path = "/home/nano/.gemini/antigravity/brain/d1e841ae-e4f8-45b2-8f2c-8e0d71c72336/.system_generated/logs/transcript.jsonl"
print("File exists:", os.path.exists(jsonl_path))
if os.path.exists(jsonl_path):
    print("File size:", os.path.getsize(jsonl_path))
    
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            try:
                step = json.loads(line)
                tool_calls = step.get("tool_calls", [])
                if tool_calls:
                    for tc in tool_calls:
                        if tc.get("name") == "send_message":
                            msg = tc["args"].get("Message", "")
                            print(f"Step {idx}: Message len: {len(msg)}")
                            # Escribir todo el mensaje sin truncar
                            with open(f"/home/nano/Documentos/NeuroBabySim/doc/subagent_msg_{idx}.md", "w", encoding="utf-8") as out:
                                out.write(msg)
                            print(f"Written to doc/subagent_msg_{idx}.md")
            except Exception as e:
                pass
