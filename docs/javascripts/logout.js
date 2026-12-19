(function () {
  function injectLogoutButton() {
    if (document.querySelector(".nuvemjr-logout-btn")) return;
    var headerInner = document.querySelector(".md-header__inner");
    if (!headerInner) return;

    var link = document.createElement("a");
    link.href = "/_auth/logout";
    link.className = "md-header__button nuvemjr-logout-btn";
    link.title = "Sair";
    link.setAttribute("aria-label", "Sair da documentação");
    link.innerHTML =
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true">' +
      '<path d="M16 13v-2H7V8l-5 4 5 4v-3h9zm3-10H9c-1.1 0-2 .9-2 2v4h2V5h10v14H9v-4H7v4c0 1.1.9 2 2 2h10c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2z"/>' +
      "</svg>" +
      '<span class="nuvemjr-logout-label">Sair</span>';

    headerInner.appendChild(link);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", injectLogoutButton);
  } else {
    injectLogoutButton();
  }
})();
