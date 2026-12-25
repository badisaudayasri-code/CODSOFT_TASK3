
document.addEventListener("DOMContentLoaded", function () {
    const searchInput = document.querySelector(
        '.search-form input[name="search"]'
    );

    if (searchInput) {
        searchInput.addEventListener("keydown", function (event) {
            if (event.key === "Escape") {
                searchInput.value = "";
            }
        });
    }
});
