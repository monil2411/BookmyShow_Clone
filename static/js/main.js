document.addEventListener('DOMContentLoaded', () => {
    // 1. Seat Selection Logic
    const seatGrid = document.querySelector('.seats-grid');
    if (seatGrid) {
        const selectedSeatsInput = document.getElementById('selected-seats-input');
        const proceedBtn = document.getElementById('proceed-booking-btn');
        const selectedSeatsBadgeList = document.getElementById('selected-seats-badges');
        const totalSeatsCount = document.getElementById('total-seats-count');
        const totalPriceDisplay = document.getElementById('total-price-display');
        const bookingForm = document.getElementById('seat-booking-form');

        let selectedSeats = [];

        seatGrid.addEventListener('click', (e) => {
            const seat = e.target.closest('.seat-item');
            
            // Ignore if not a seat, or if it is already booked
            if (!seat || seat.classList.contains('booked')) {
                return;
            }

            const seatId = seat.dataset.seatId;
            const seatLabel = seat.dataset.seatLabel;
            const seatPrice = parseFloat(seat.dataset.price);

            if (seat.classList.contains('selected')) {
                // Deselect
                seat.classList.remove('selected');
                selectedSeats = selectedSeats.filter(s => s.id !== seatId);
            } else {
                // Select
                seat.classList.add('selected');
                selectedSeats.push({
                    id: seatId,
                    label: seatLabel,
                    price: seatPrice
                });
            }

            // Update UI & Form Inputs
            updateSeatSelectionUI();
        });

        function updateSeatSelectionUI() {
            // Update hidden input
            const idsStr = selectedSeats.map(s => s.id).join(',');
            selectedSeatsInput.value = idsStr;

            // Enable/disable proceed button
            if (selectedSeats.length > 0) {
                proceedBtn.removeAttribute('disabled');
            } else {
                proceedBtn.setAttribute('disabled', 'true');
            }

            // Update seat badges count
            totalSeatsCount.textContent = selectedSeats.length;

            // Update seat badges list
            if (selectedSeatsBadgeList) {
                selectedSeatsBadgeList.innerHTML = '';
                if (selectedSeats.length === 0) {
                    selectedSeatsBadgeList.innerHTML = '<span class="text-muted fs-7">None selected</span>';
                } else {
                    selectedSeats.forEach(s => {
                        const badge = document.createElement('span');
                        badge.className = 'badge bg-danger me-1 mb-1 fs-6';
                        badge.textContent = s.label;
                        selectedSeatsBadgeList.appendChild(badge);
                    });
                }
            }

            // Calculate & display total price
            const totalPrice = selectedSeats.reduce((sum, s) => sum + s.price, 0);
            totalPriceDisplay.textContent = `₹${totalPrice.toFixed(2)}`;
        }
    }

    // 2. Alert Auto-Dismiss
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) {
                bsAlert.close();
            }
        }, 5000);
    });
});
