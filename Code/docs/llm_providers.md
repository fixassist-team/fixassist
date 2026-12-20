# LLM: mỗi người tự dùng key free của mình

**Quy tắc:** key để trong biến môi trường `FIXASSIST_LLM_KEY`, KHÔNG commit, KHÔNG gửi lên nhóm chat.
Config cá nhân `configs/<tên>.yaml` đã được .gitignore.

## Gợi ý provider free (OpenAI-compatible → chỉ đổi `base_url` + `model`)
| Provider | Lấy key | base_url | model gợi ý | Ghi chú |
|---|---|---|---|---|
| Google Gemini | aistudio.google.com → Get API key | `https://generativelanguage.googleapis.com/v1beta/openai/` | `gemini-2.5-flash` | Free tier tốt nhất cho code; giới hạn RPM/ngày |
| OpenRouter | openrouter.ai/keys | `https://openrouter.ai/api/v1` | model có hậu tố `:free` (vd Qwen/DeepSeek coder) | Nhiều model free, giới hạn ~50 req/ngày nếu chưa nạp |
| Groq | console.groq.com/keys | `https://api.groq.com/openai/v1` | model Llama/Qwen đang có | Rất nhanh, giới hạn token/phút |
| Ollama (local, máy có GPU) | không cần key | `http://localhost:11434/v1` | `qwen2.5-coder:7b` | Không giới hạn, chậm hơn |

Model/hạn mức free thay đổi thường xuyên → kiểm tra trang provider trước khi dùng.

## Ví dụ `configs/me.yaml`
```yaml
repo: ../benchmark_repos/mini-claim
bugs_dir: benchmark_proxy/bugs
test_cmd: "python -m pytest -q -p no:cacheprovider {tests} --timeout 120"
llm:
  provider: openai
  base_url: https://generativelanguage.googleapis.com/v1beta/openai/
  model: gemini-2.5-flash
  api_key_env: FIXASSIST_LLM_KEY
  temperature: 0.2
```
```bash
export FIXASSIST_LLM_KEY=...      # hoặc để trong file .env riêng (đã gitignore)
python run.py --config configs/me.yaml --bug mc_001 --mode no-gate
```

## Lưu ý cho thực nghiệm
- Kết quả trên proxy với model free chỉ để **debug/phát triển**.
- Số liệu chính thức trong báo cáo = leader chạy trong GreenNode với LLM nội bộ (`provider: anthropic`), cùng 1 model cho mọi cấu hình.
- Ghi rõ provider/model trong mô tả PR khi báo kết quả.
- Gặp lỗi 429 (rate limit): giảm `--seeds`, chạy ít bug, hoặc đổi provider.
