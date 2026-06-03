// Project-specific JS.
// Здесь оставлена только логика завершения проекта.
// Логика участия вынесена в static/js/project_participation.js,
// чтобы не было двойных обработчиков и неверного счётчика участников.

(function () {
  function getCookie(name) {
    const cookies = document.cookie ? document.cookie.split(";") : [];

    for (const cookie of cookies) {
      const trimmedCookie = cookie.trim();

      if (trimmedCookie.startsWith(name + "=")) {
        return decodeURIComponent(trimmedCookie.slice(name.length + 1));
      }
    }

    return "";
  }

  async function completeProject(button) {
    const projectId = button.dataset.id;

    if (!projectId) {
      return;
    }

    button.disabled = true;

    try {
      const response = await fetch(`/projects/${projectId}/complete/`, {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "X-CSRFToken": getCookie("csrftoken"),
        },
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok || data.status !== "ok") {
        throw new Error(data.error || "Не удалось завершить проект.");
      }

      const statusElement = document.querySelector(".project-status-black");

      if (statusElement) {
        statusElement.textContent = "Закрыт";
      }

      button.remove();
    } catch (error) {
      alert(error.message);
      button.disabled = false;
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    const completeButton = document.getElementById("complete-project-btn");

    if (!completeButton) {
      return;
    }

    completeButton.addEventListener("click", (event) => {
      event.preventDefault();
      completeProject(completeButton);
    });
  });
})();