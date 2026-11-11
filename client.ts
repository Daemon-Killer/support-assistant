async function sendTicket(payload: Record<string, unknown>) {
    const url = "http://127.0.0.1:8000/tickets/normalize";
    try {
        const response = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
            signal: AbortSignal.timeout(2000), // 2-second timeout
        });

        const data = await response.json();
        console.log(`Status: ${response.status}`);
        console.log("Body:", data);
    } catch (err: any) {
        if (err.name === "TimeoutError") {
            console.error("Request timed out after 2000ms");
        } else {
            console.error("Network/connection error:", err.message);
        }
    }
}

// 1. Test Valid Ticket
console.log("--- Sending Valid Ticket ---");
await sendTicket({ id: "T-01", status: " OPEN ", title: " Login fails " });

// 2. Test Invalid Ticket (missing ID)
console.log("\n--- Sending Invalid Ticket ---");
await sendTicket({ status: "open", title: "Missing ID" });