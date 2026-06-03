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

  function createParticipantItem(user) {
    const item = document.createElement("li");
    item.setAttribute("data-participant-id", user.id);

    const link = document.createElement("a");
    link.href = user.profile_url;

    if (user.avatar_url) {
      const avatar = document.createElement("img");
      avatar.src = user.avatar_url;
      avatar.alt = `${user.surname} ${user.name}`;
      avatar.width = 32;
      avatar.height = 32;
      link.appendChild(avatar);
    }

    const name = document.createElement("span");
    name.textContent = `${user.surname} ${user.name}`;
    link.appendChild(name);

    item.appendChild(link);

    return item;
  }

  function updateEmptyState(list, emptyElement) {
    if (!list || !emptyElement) {
      return;
    }

    const hasParticipants = list.querySelector("[data-participant-id]") !== null;
    emptyElement.hidden = hasParticipants;
  }

  async function toggleParticipation(button) {
    const url = button.dataset.participationUrl;
    const countElement = document.querySelector("[data-participants-count]");
    const list = document.querySelector("[data-participants-list]");
    const emptyElement = document.querySelector("[data-participants-empty]");

    if (!url) {
      return;
    }

    button.disabled = true;

    try {
      const response = await fetch(url, {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "X-CSRFToken": getCookie("csrftoken"),
        },
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok || data.status !== "ok") {
        throw new Error(data.error || "Не удалось изменить участие.");
      }

      if (countElement) {
        countElement.textContent = data.participants_count;
      }

      if (data.participating) {
        button.textContent = "Отказаться от участия";
        button.dataset.participating = "true";

        if (list && data.user && !list.querySelector(`[data-participant-id="${data.user.id}"]`)) {
          list.appendChild(createParticipantItem(data.user));
        }
      } else {
        button.textContent = "Участвовать";
        button.dataset.participating = "false";

        if (list && data.user) {
          const item = list.querySelector(`[data-participant-id="${data.user.id}"]`);

          if (item) {
            item.remove();
          }
        }
      }

      updateEmptyState(list, emptyElement);
    } catch (error) {
      alert(error.message);
    } finally {
      button.disabled = false;
    }
  }

  document.addEventListener(
    "click",
    (event) => {
      const button = event.target.closest("[data-participation-button]");

      if (!button) {
        return;
      }

      event.preventDefault();
      event.stopPropagation();
      event.stopImmediatePropagation();

      toggleParticipation(button);
    },
    true
  );

  document.addEventListener("DOMContentLoaded", () => {
    const list = document.querySelector("[data-participants-list]");
    const emptyElement = document.querySelector("[data-participants-empty]");

    updateEmptyState(list, emptyElement);
  });
})();