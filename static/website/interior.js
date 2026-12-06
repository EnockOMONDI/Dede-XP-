const menuButton = document.getElementById("mobileToggle");
const mobileMenu = document.getElementById("mobileNav");

if (menuButton && mobileMenu) {
  menuButton.setAttribute("aria-controls", mobileMenu.id);

  function setMenu(open) {
    mobileMenu.classList.toggle("open", open);
    menuButton.setAttribute("aria-expanded", String(open));
    menuButton.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    menuButton.textContent = open ? "×" : "☰";
  }

  menuButton.addEventListener("click", () => setMenu(!mobileMenu.classList.contains("open")));
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && mobileMenu.classList.contains("open")) {
      setMenu(false);
      menuButton.focus();
    }
  });
  window.matchMedia("(min-width: 1024px)").addEventListener("change", event => {
    if (event.matches) setMenu(false);
  });
}
