# `evals/`: kiểm thử

Sau mỗi lần sửa luật:

```bash
python3 evals/run_evals.py selftest
```

Lệnh này kiểm tra schema, từng mẫu dò với ví dụ đúng sai của nó, một nhóm câu đối chứng không được bắt nhầm, và gọi thử MCP Server.

## Chấm bài viết của một AI

1. `python3 evals/run_evals.py prompts` xuất 20 đề bài.
2. Cho AI làm từng đề, một lần có preset và một lần không. Lưu vào `evals/outputs/<tên-model>/<id>.md`.
3. `python3 evals/run_evals.py score evals/outputs/<tên-model>` xuất `report.md` và phiếu chấm trong `judge/`.
4. Người biên tập, hoặc một AI khác với AI làm bài, chấm phiếu theo `rubric.json`.

Bộ dò chỉ thấy lỗi có mẫu rõ. Bài không bị bắt lỗi nào vẫn có thể gượng, nên bước 4 mới quyết định.
