
// ========================================
// THEME MANAGEMENT
// ========================================

const root = document.documentElement;
const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");
const themeLabel = document.getElementById("themeLabel");

const mobileThemeToggle = document.getElementById("mobileThemeToggle");
const mobileThemeIcon = document.getElementById("mobileThemeIcon");
const mobileThemeLabel = document.getElementById("mobileThemeLabel");

function applyTheme(theme) {
    root.dataset.theme = theme;

    const icon = theme === "dark" ? "☀" : "☾";
    const label = theme === "dark" ? "Light mode" : "Dark mode";

    if (themeIcon) themeIcon.textContent = icon;
    if (themeLabel) themeLabel.textContent = label;

    if (mobileThemeIcon) mobileThemeIcon.textContent = icon;
    if (mobileThemeLabel) mobileThemeLabel.textContent = label;
}

applyTheme(localStorage.getItem("portfolio-theme") || "dark");

function toggleTheme() {
    const next = root.dataset.theme === "dark" ? "light" : "dark";

    localStorage.setItem("portfolio-theme", next);
    applyTheme(next);
}

themeToggle?.addEventListener("click", toggleTheme);
mobileThemeToggle?.addEventListener("click", toggleTheme);


// ========================================
// MOBILE NAVIGATION
// ========================================

const menuToggle = document.getElementById("mobileMenuToggle");
const navigation = document.getElementById("mobileNavigation");

function closeMobileMenu() {
    navigation?.classList.remove("open");
    document.body.classList.remove("mobile-menu-open");

    menuToggle?.setAttribute("aria-expanded", "false");
}

menuToggle?.addEventListener("click", () => {
    const open = !navigation?.classList.contains("open");

    navigation?.classList.toggle("open", open);
    document.body.classList.toggle("mobile-menu-open", open);

    menuToggle.setAttribute("aria-expanded", String(open));
});

// Close after selecting a navigation link.
navigation?.querySelectorAll(".nav-link").forEach((link) => {
    link.addEventListener("click", closeMobileMenu);
});

// Close when clicking or tapping outside the menu and hamburger button.
document.addEventListener("click", (event) => {
    if (!navigation?.classList.contains("open")) return;

    const clickedInsideNavigation = navigation.contains(event.target);
    const clickedMenuToggle = menuToggle?.contains(event.target);

    if (!clickedInsideNavigation && !clickedMenuToggle) {
        closeMobileMenu();
    }
});

// Close when resizing back to desktop.
window.addEventListener("resize", () => {
    if (window.innerWidth > 800) {
        closeMobileMenu();
    }
});


// ========================================
// LIVE INDIA CLOCK AND DATE
// ========================================

const liveClock = document.getElementById("liveClock");
const liveDate = document.getElementById("liveDate");

const mobileLiveClock = document.getElementById("mobileLiveClock");
const mobileLiveDate = document.getElementById("mobileLiveDate");

function updateIndiaClock() {
    const now = new Date();

    const timeFormatter = new Intl.DateTimeFormat("en-IN", {
        timeZone: "Asia/Kolkata",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hour12: false
    });

    const dateFormatter = new Intl.DateTimeFormat("en-IN", {
        timeZone: "Asia/Kolkata",
        weekday: "short",
        day: "2-digit",
        month: "short",
        year: "numeric"
    });

    const formattedTime = timeFormatter.format(now);
    const formattedDate = dateFormatter.format(now);

    if (liveClock) liveClock.textContent = formattedTime;
    if (liveDate) liveDate.textContent = formattedDate;

    if (mobileLiveClock) mobileLiveClock.textContent = formattedTime;
    if (mobileLiveDate) mobileLiveDate.textContent = formattedDate;
}

if (liveClock || liveDate || mobileLiveClock || mobileLiveDate) {
    updateIndiaClock();
    setInterval(updateIndiaClock, 1000);
}


// ========================================
// HOMEPAGE DEPLOYMENT INTRO AND SOUND
// ========================================

const intro = document.getElementById("deploymentIntro");
const soundButton = document.getElementById("soundEnable");

if (intro) {

    const stages = [...intro.querySelectorAll(".pipeline-stage")];

    let audioContext = null;
    let soundStarted = false;

    function tone(freq, start, duration, volume, type = "sine") {
        if (!audioContext) return;

        const osc = audioContext.createOscillator();
        const gain = audioContext.createGain();

        const when = audioContext.currentTime + start;

        osc.type = type;
        osc.frequency.setValueAtTime(freq, when);

        gain.gain.setValueAtTime(0.0001, when);
        gain.gain.linearRampToValueAtTime(volume, when + 0.035);
        gain.gain.exponentialRampToValueAtTime(
            0.0001,
            when + duration
        );

        osc.connect(gain);
        gain.connect(audioContext.destination);

        osc.start(when);
        osc.stop(when + duration);
    }

    async function playSound() {
        if (soundStarted) return;

        try {
            const AudioCtx =
                window.AudioContext || window.webkitAudioContext;

            if (!AudioCtx) {
                throw new Error("Web Audio unavailable");
            }

            audioContext = audioContext || new AudioCtx();

            if (audioContext.state === "suspended") {
                await audioContext.resume();
            }

            tone(440, 0, .18, .10, "square");
            tone(660, .2, .2, .09);
            tone(880, .45, .25, .09);
            tone(520, 1, .12, .07, "triangle");
            tone(740, 1.35, .12, .07, "triangle");
            tone(920, 2, .18, .08);
            tone(659, 3.65, .55, .10);
            tone(880, 3.85, .65, .10);
            tone(1047, 4.05, .8, .09);

            soundStarted = true;

            if (soundButton) {
                soundButton.textContent = "✓ Sound enabled";
                soundButton.disabled = true;
            }

        } catch (err) {
            console.info(
                "Browser autoplay policy blocked sound; visitor can retry.",
                err
            );
        }
    }

    function startIntro() {

        intro.classList.add("playing");

        stages.forEach((stage, index) => {

            setTimeout(() => {

                stages.forEach((item, itemIndex) => {

                    item.classList.toggle(
                        "active",
                        itemIndex === index
                    );

                    if (itemIndex < index) {
                        item.classList.add("completed");
                    }

                });

            }, 450 + index * 850);

        });

        playSound();

        setTimeout(() => {

            intro.classList.remove("playing");
            intro.setAttribute("aria-hidden", "true");

        }, 7000);
    }

    soundButton?.addEventListener("click", playSound);

    if (document.readyState === "complete") {
        startIntro();
    } else {
        window.addEventListener("load", startIntro, { once: true });
    }
}


// ========================================
// GLOBAL CONTACT CARD
// ========================================

const contactToggle = document.getElementById("contactToggle");
const contactOverlay = document.getElementById("contactOverlay");
const contactClose = document.getElementById("contactClose");

function openContactCard() {
    if (!contactOverlay) return;

    contactOverlay.classList.add("visible");
    contactOverlay.setAttribute("aria-hidden", "false");

    contactToggle?.setAttribute("aria-expanded", "true");
    contactClose?.focus();
}

function closeContactCard() {
    if (!contactOverlay) return;

    contactOverlay.classList.remove("visible");
    contactOverlay.setAttribute("aria-hidden", "true");

    contactToggle?.setAttribute("aria-expanded", "false");
    contactToggle?.focus();
}

contactToggle?.addEventListener("click", openContactCard);
contactClose?.addEventListener("click", closeContactCard);

contactOverlay?.addEventListener("click", (event) => {
    if (event.target === contactOverlay) {
        closeContactCard();
    }
});

document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
        if (contactOverlay?.classList.contains("visible")) {
            closeContactCard();
        }

        closeMobileMenu();
    }
});
