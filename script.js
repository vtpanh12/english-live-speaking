const chatBox = document.getElementById('chat-box');
const inputText = document.getElementById('input-text');
const btnSend = document.getElementById('btn-send');
const btnMic = document.getElementById('btn-mic');
const loadingText = document.getElementById('loading-text');

// 1. Hàm in tin nhắn lên màn hình
function addMessage(text, sender) {
    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message');
    msgDiv.classList.add(sender === 'user' ? 'msg-user' : 'msg-ai');
    if (sender === 'ai') {
        // MÁY HÚT BỤI: Tìm tất cả những chỗ có từ 2 dấu Enter trở lên, ép nó xuống còn 1 dấu Enter
        let vanBanSach = text.replace(/\n{2,}/g, '\n');
        
        // Đưa văn bản đã hút bụi cho người phiên dịch
        msgDiv.innerHTML = marked.parse(vanBanSach);
    } else {
        msgDiv.innerText = text; 
    }
    chatBox.appendChild(msgDiv);
    chatBox.scrollTop = chatBox.scrollHeight; // Cuộn xuống cuối
}

// 2. Hàm gọi API Backend (Giao hàng)
async function goiBackendAI(thungCarton) {
    loadingText.style.display = 'block'; 
    try {
        const phanHoi = await fetch("http://localhost:8000/api/ai/nhan-dien-giong-noi/", {
            method: "POST",
            body: thungCarton
        });
        const ketQua = await phanHoi.json();
        
        if(ketQua.loi) {
            addMessage("❌ Lỗi: " + ketQua.loi, "ai");
        } else {
            addMessage(ketQua.nhan_xet_cua_ai, "ai");
        }
    } catch (loi) {
        addMessage("❌ Lỗi kết nối máy chủ! Hãy kiểm tra lại Terminal (Uvicorn).", "ai");
    }
    loadingText.style.display = 'none'; 
}

// 3. Logic Gửi tin nhắn chữ
btnSend.addEventListener('click', () => {
    const text = inputText.value.trim();
    if (text === "") return;
    
    addMessage(text, "user");
    inputText.value = ""; 
    
    const thungCarton = new FormData();
    thungCarton.append("doan_text", text);
    goiBackendAI(thungCarton);
});

inputText.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') btnSend.click();
});

// 4. Logic Thu âm bằng Micro
let mayThuAm;
let roHungAmThanh = [];
let dangThuAm = false;

btnMic.addEventListener('click', async () => {
    if (!dangThuAm) {
        // --- BẬT MIC ---
        try {
            const luongAmThanh = await navigator.mediaDevices.getUserMedia({ audio: true });
            mayThuAm = new MediaRecorder(luongAmThanh);
            
            mayThuAm.ondataavailable = (suKien) => {
                if (suKien.data.size > 0) roHungAmThanh.push(suKien.data);
            };

            mayThuAm.onstop = async () => {
                const fileHoanChinh = new Blob(roHungAmThanh, { type: 'audio/webm' });
                
                // 1. LẤY CÂU CHỮ NGƯỜI DÙNG ĐÃ GÕ TRONG KHUNG
                const cauDinhNoi = inputText.value.trim();
                
                // 2. In thông báo lên màn hình cho đẹp
                if (cauDinhNoi !== "") {
                    addMessage("🎤 Đã ghi âm câu: " + cauDinhNoi, "user");
                } else {
                    addMessage("🎤 Đã gửi một đoạn ghi âm...", "user");
                }
                
                // 3. Chuẩn bị thùng carton
                const thungCarton = new FormData();
                thungCarton.append("file_ghi_am", fileHoanChinh, "giong_noi_cua_toi.webm");
                
                // BƯỚC ĐỘT PHÁ: NẾU CÓ CHỮ, NHÉT LUÔN CHỮ VÀO THÙNG CARTON
                if (cauDinhNoi !== "") {
                    thungCarton.append("doan_text", cauDinhNoi);
                }
                
                // Gửi Shipper mang đi
                goiBackendAI(thungCarton);
                
                roHungAmThanh = []; 
                // Không xóa khung chữ ngay, nhỡ người dùng muốn đọc lại câu đó lần nữa để cải thiện
            };

            mayThuAm.start();
            dangThuAm = true;
            btnMic.classList.add("recording"); 
            btnMic.innerText = "🛑";
            inputText.placeholder = "Đang thu âm... Bấm nút đỏ để dừng.";
            inputText.disabled = true;

        } catch (loi) {
            alert("Vui lòng cho phép trình duyệt sử dụng Micro nhé!");
        }
    } else {
        // --- TẮT MIC ---
        mayThuAm.stop();
        mayThuAm.stream.getTracks().forEach(track => track.stop()); 
        dangThuAm = false;
        btnMic.classList.remove("recording");
        btnMic.innerText = "🎙️";
        inputText.placeholder = "Gõ câu tiếng Anh của bạn vào đây...";
        inputText.disabled = false;
    }
});