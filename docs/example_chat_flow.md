## Example WhatsApp Chat Flow

Customer: Hi  
Bot: Welcome! Reply with:  
1️⃣ Book Taxi  
2️⃣ Fare Estimate  
3️⃣ Contact Support

Customer: 1  
Bot: 📍 Send your pickup location (text).

Customer: MG Road Metro  
Bot: 🏁 Send your drop location (text).

Customer: Airport T2  
Bot: Estimated fare: ₹280 (Distance 9.8 km, ETA 30 min)  
Pickup time?  
1️⃣ Now  
2️⃣ Schedule

Customer: Now  
Bot: Please confirm:  
Pickup: MG Road Metro  
Drop: Airport T2  
Time (UTC): 2026-03-16 12:10  
Estimated fare: ₹280  
Reply yes to confirm or no to cancel.

Customer: yes  
Bot: ✅ Booking confirmed! Finding the nearest driver... (Booking ID: 42)  
Bot: 🚕 Ride request sent to the nearest driver (Ravi). Waiting for acceptance.

Driver app (WebSocket): booking_offer { id: 42, pickup_text: "...", ... }

Driver: Accept  
Bot to customer: ✅ Driver accepted! Driver: Ravi (+91xxxx). Pickup: MG Road Metro. Booking ID: 42

