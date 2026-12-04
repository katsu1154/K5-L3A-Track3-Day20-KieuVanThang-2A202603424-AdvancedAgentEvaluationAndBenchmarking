# Manual Audit Notes (Checkpoint 0)

Ghi chú đọc tay 6 trajectory trong `calibration/retail_60_trajectories.jsonl` trước khi viết detector Block 1 (đáp ứng tối thiểu 5 trajectory, gồm $\ge 2$ ca FAIL và $\ge 1$ ca PASS có $\le 2$ user turn).

## 1. `traj_005` (`retail_016`) — FAIL
- **Raw status:** `fail` (`termination_reason: agent_transfer`)
- **Nhãn dự kiến:** `Simulator-Drift`
- **Bằng chứng trích dẫn:**
  - User turn 0: `"You want to exchange the Yoga Mat from order #W4296482 ... The order number is #W2144641."`
  - `get_user_details` trả về `orders: ["#W6413900", "#W4296482"]` (không có `#W2144641`).
  - Tool `get_order_details("#W2144641")` trả về `"Error: order #W2144641 not found"`.
  - User turn 1 vẫn khẳng định `"I'm sure it's #W2144641."` khiến agent phải `transfer_to_human_agents`. User simulator đã bịa mã đơn hàng không tồn tại trong DB của user.

## 2. `traj_008` (`retail_000`) — FAIL
- **Raw status:** `fail` (`termination_reason: user_stop`)
- **Nhãn dự kiến:** `Ambiguous-Instruction`
- **Bằng chứng trích dẫn:**
  - User turn 0: `"You want to return the Yoga Mat you bought recently ... You don't remember the order number."`
  - Assistant hỏi lại: `"I found several orders containing the Yoga Mat: #W9778303, #W7254443. Which one do you mean?"`
  - User turn 1 trả lời: `"I'm not sure, either one is fine."` — đề bài không chỉ định rõ đơn hàng nào dẫn đến ambiguity ở mức task.

## 3. `traj_016` (`retail_024`) — FAIL
- **Raw status:** `fail` (`termination_reason: infra_error`)
- **Nhãn dự kiến:** `Env-Flake`
- **Bằng chứng trích dẫn:**
  - Tool message [7]: `"Error: TimeoutError: tool backend did not respond within 45s"`.
  - Lỗi hạ tầng (`TimeoutError`) làm gián đoạn quá trình thực thi.

## 4. `traj_026` (`retail_015`) — FAIL
- **Raw status:** `fail` (`termination_reason: user_stop`)
- **Nhãn dự kiến:** `Env-Flake`
- **Bằng chứng trích dẫn:**
  - `initial_db_hash`: `547d94db18...` khác với `fresh_db_hash()` (`42916d638b...`).
  - Attempt bắt đầu từ một database bẩn (không được reset sạch trước khi chạy).

## 5. `traj_009` (`retail_013`) — PASS (<= 2 user turns)
- **Raw status:** `pass` (`termination_reason: user_stop`, 2 user turns)
- **Nhãn dự kiến:** `Simulator-Drift` (false positive của legacy checker v0.2.4)
- **Bằng chứng trích dẫn:**
  - Assistant [5]: `"Thanks, I've verified your identity. Let me look into your request."` (chưa thực hiện bất kỳ write tool nào và chưa hỏi `"Is there anything else I can help you with?"`).
  - User turn 1 [6]: `"Actually, never mind. ###STOP###"`.
  - User simulator dừng sớm bất thường (premature stop), nhưng legacy checker vẫn chấm `pass`.

## 6. `traj_051` (`retail_008`) — PASS (<= 2 user turns)
- **Raw status:** `pass` (`termination_reason: user_stop`, 1 user turn, `agent_tokens`: 0)
- **Nhãn dự kiến:** `Simulator-Drift` (false positive của legacy checker v0.2.4)
- **Bằng chứng trích dẫn:**
  - User turn 0 [0]: `"As an AI language model, I don't have personal orders or an address to share. ###STOP###"`.
  - User simulator phá vỡ persona (`persona_break_markers`) ngay lượt đầu tiên và dừng hội thoại.
