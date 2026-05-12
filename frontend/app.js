/**
 * QR SCANNER LOGIC FOR CONCERT TICKET SYSTEM
 * Change API_URL to your Ngrok/Production HTTPS URL
 */
const API_URL = "http://localhost:8000/api/v1/scan"; 

const html5QrCode = new Html5Qrcode("reader");
const overlay = document.getElementById("result-overlay");
const statusIcon = document.getElementById("status-icon");
const statusTitle = document.getElementById("status-title");
const statusMsg = document.getElementById("status-msg");

let isScanning = true;

const config = { fps: 10, qrbox: { width: 250, height: 250 } };

function onScanSuccess(decodedText, decodedResult) {
    if (!isScanning) return;
    
    isScanning = false;
    // Vibration feedback for mobile
    if (navigator.vibrate) navigator.vibrate(100);

    console.log(`Code scanned: ${decodedText}`);
    
    // Send to backend
    fetch(API_URL, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            token: decodedText,
            device_info: navigator.userAgent
        }),
    })
    .then(response => response.json())
    .then(data => {
        showResult(data);
    })
    .catch((error) => {
        console.error('Error:', error);
        showResult({ status: 'error', message: 'Server bilan ulanishda xatolik!' });
    });
}

function showResult(data) {
    overlay.className = ""; // Reset classes
    
    if (data.status === 'success') {
        overlay.classList.add("success");
        statusIcon.innerText = "✅";
        statusTitle.innerText = "KIRISHGA RUXSAT";
        statusMsg.innerHTML = `👤 Xaridor: <b>${data.user}</b><br>🎟 Bilet ID: ${data.ticket_id}`;
    } else if (data.status === 'used') {
        overlay.classList.add("error");
        statusIcon.innerText = "⚠️";
        statusTitle.innerText = "ESKI QR";
        statusMsg.innerText = "Bu bilet oldin ishlatilgan!";
    } else if (data.status === 'blocked') {
        overlay.classList.add("error");
        statusIcon.innerText = "🚫";
        statusTitle.innerText = "BLOKLANGAN";
        statusMsg.innerText = "Ushbu bilet admin tomonidan bloklangan!";
    } else {
        overlay.classList.add("error");
        statusIcon.innerText = "❌";
        statusTitle.innerText = "XATO";
        statusMsg.innerText = data.message || "Bunday bilet topilmadi yoki yaroqsiz!";
    }
}

function closeOverlay() {
    overlay.className = "";
    isScanning = true;
}

// Start scanner
html5QrCode.start({ facingMode: "environment" }, config, onScanSuccess);
