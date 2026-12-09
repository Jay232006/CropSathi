const navigation = document.querySelector("#primary-navigation");
const navToggle = document.querySelector(".nav-toggle");

if (navigation && navToggle) {
  navToggle.addEventListener("click", () => {
    const isOpen = navToggle.getAttribute("aria-expanded") === "true";
    navToggle.setAttribute("aria-expanded", String(!isOpen));
    navigation.classList.toggle("is-open", !isOpen);
  });

  const currentPage = window.location.pathname.split("/").pop() || "index.html";
  navigation.querySelectorAll("a").forEach((link) => {
    const linkPage = new URL(link.href).pathname.split("/").pop();
    if (linkPage === currentPage) {
      link.setAttribute("aria-current", "page");
    }
  });
}
