
document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("usernameSearch");
    const userCards = document.querySelectorAll(".explore-user-card");
    const emptyMessage = document.getElementById("searchEmpty");

    if (!searchInput) return;

    // Instant client-side filtering of the users already displayed
    searchInput.addEventListener("input", function () {

        const searchValue = searchInput.value.toLowerCase().trim();
        let visibleUsers = 0;

        userCards.forEach(function (card) {

            const username = card.dataset.username.toLowerCase();

            if (username.includes(searchValue)) {
                card.style.display = "";
                visibleUsers++;
            } else {
                card.style.display = "none";
            }

        });

        if (emptyMessage) {
            emptyMessage.style.display =
                visibleUsers === 0 ? "block" : "none";
        }

    });

});
