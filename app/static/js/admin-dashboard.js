document.addEventListener("DOMContentLoaded", function () {

    // Sidebar toggle
    const sidebar = document.getElementById("sidebar");
    const toggleButton = document.getElementById("sidebar-toggle");

    if (sidebar && toggleButton) {
        toggleButton.addEventListener("click", function () {
            const collapsed = sidebar.classList.toggle("collapsed");

            toggleButton.setAttribute(
                "aria-label",
                collapsed ? "Expand sidebar" : "Collapse sidebar"
            );
        });
    }

    // Location and timezone
    const locationElement = document.getElementById("location");
    const clockElement = document.getElementById("clock");
    const dateElement = document.getElementById("date");

    let detectedTimezone = null;

    async function detectLocation() {
        try {
            const response = await fetch("https://ipapi.co/json/");

            if (!response.ok) {
                throw new Error("Location service unavailable");
            }

            const data = await response.json();

            if (data.error || !data.country_name) {
                throw new Error("Location detection failed");
            }

            const region = data.region_code || data.region;
            const country = data.country_name;

            locationElement.textContent =
                region && country
                    ? `${region}, ${country}`
                    : country || "Location unavailable";

            detectedTimezone = data.timezone || null;

        } catch (error) {
            locationElement.textContent = "Location unavailable";
            console.error("Location detection error:", error);
        }

        updateDateTime();
    }

    // Live clock and date
    function updateDateTime() {
        const now = new Date();

        const options = {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
            hour12: true
        };

        const dateOptions = {
            weekday: "short",
            day: "2-digit",
            month: "short",
            year: "numeric"
        };

        if (detectedTimezone) {
            options.timeZone = detectedTimezone;
            dateOptions.timeZone = detectedTimezone;
        }

        clockElement.textContent =
            new Intl.DateTimeFormat("en-IN", options).format(now);

        dateElement.textContent =
            new Intl.DateTimeFormat("en-IN", dateOptions).format(now);
    }

    detectLocation();

    updateDateTime();
    setInterval(updateDateTime, 1000);

});