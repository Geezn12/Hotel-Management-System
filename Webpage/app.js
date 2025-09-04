const apiUrl = "http://127.0.0.1:5000/api";

// navigation
function showSection(sectionId) {
  document.querySelectorAll(".content").forEach(sec => sec.classList.add("hidden"));
  document.getElementById(sectionId).classList.remove("hidden");
}

// ------- ROOMS -------
document.getElementById("roomForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const room = {
    room_number: document.getElementById("roomNumber").value,
    room_type: document.getElementById("roomType").value,
    price: document.getElementById("roomPrice").value
  };
  await fetch(`${apiUrl}/rooms`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(room) });
  loadRooms();
});

async function loadRooms() {
  const res = await fetch(`${apiUrl}/rooms`);
  const rooms = await res.json();
  const list = document.getElementById("roomsList");
  list.innerHTML = "";
  rooms.forEach(r => {
    const li = document.createElement("li");
    li.textContent = `ID: ${r.id}, ${r.room_number} - ${r.room_type}, $${r.price}`;
    list.appendChild(li);
  });
}

// ------- CUSTOMERS -------
document.getElementById("customerForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const customer = {
    name: document.getElementById("customerName").value,
    email: document.getElementById("customerEmail").value,
    phone: document.getElementById("customerPhone").value
  };
  await fetch(`${apiUrl}/customers`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(customer) });
  loadCustomers();
});

async function loadCustomers() {
  const res = await fetch(`${apiUrl}/customers`);
  const customers = await res.json();
  const list = document.getElementById("customersList");
  list.innerHTML = "";
  customers.forEach(c => {
    const li = document.createElement("li");
    li.textContent = `ID: ${c.id}, ${c.name}, ${c.email}, ${c.phone}`;
    list.appendChild(li);
  });
}

// ------- BOOKINGS -------
document.getElementById("bookingForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const booking = {
    customer_id: document.getElementById("bookingCustomerId").value,
    room_id: document.getElementById("bookingRoomId").value,
    check_in: document.getElementById("checkIn").value,
    check_out: document.getElementById("checkOut").value
  };
  await fetch(`${apiUrl}/bookings`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(booking) });
  loadBookings();
});

async function loadBookings() {
  const res = await fetch(`${apiUrl}/bookings`);
  const bookings = await res.json();
  const list = document.getElementById("bookingsList");
  list.innerHTML = "";
  bookings.forEach(b => {
    const li = document.createElement("li");
    li.textContent = `Booking ${b.id}: Customer ${b.customer_id} → Room ${b.room_id} (${b.check_in} to ${b.check_out})`;
    list.appendChild(li);
  });
}

// ------- BILLS -------
document.getElementById("billForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const billBookingId = document.getElementById("billBookingId").value;
  await fetch(`${apiUrl}/bills`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ booking_id: billBookingId }) });
  loadBills();
});

async function loadBills() {
  const res = await fetch(`${apiUrl}/bills`);
  const bills = await res.json();
  const list = document.getElementById("billsList");
  list.innerHTML = "";
  bills.forEach(b => {
    const li = document.createElement("li");
    li.textContent = `Bill ${b.id}: Booking ${b.booking_id}, Amount: $${b.amount}`;
    list.appendChild(li);
  });
}

// ------- REPORTS -------
async function fetchReports() {
  const res = await fetch(`${apiUrl}/reports`);
  const data = await res.json();
  document.getElementById("reportData").innerHTML = `<pre>${JSON.stringify(data, null, 2)}</pre>`;
}

// auto-load defaults
loadRooms();
loadCustomers();
loadBookings();
loadBills();
