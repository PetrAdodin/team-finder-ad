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

  function createElement(tagName, attrs = {}, text = "") {
    const element = document.createElement(tagName);

    Object.entries(attrs).forEach(([key, value]) => {
      if (value === null || value === undefined) {
        return;
      }

      element.setAttribute(key, value);
    });

    if (text) {
      element.textContent = text;
    }

    return element;
  }

  function debounce(callback, delay) {
    let timerId = null;

    return (...args) => {
      clearTimeout(timerId);
      timerId = setTimeout(() => callback(...args), delay);
    };
  }

  async function requestJson(url, options = {}) {
    const response = await fetch(url, {
      credentials: "same-origin",
      ...options,
      headers: {
        "X-CSRFToken": getCookie("csrftoken"),
        "Content-Type": "application/json",
        ...(options.headers || {}),
      },
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(data.error || "Ошибка запроса.");
    }

    return data;
  }

  function initSkillWidget(widget) {
    if (widget.dataset.skillsInitialized === "true") {
      return;
    }

    widget.dataset.skillsInitialized = "true";

    const suggestUrl = widget.dataset.suggestUrl;
    const addUrl = widget.dataset.addUrl;

    const list = widget.querySelector("[data-skill-list]");
    const input = widget.querySelector("[data-skill-input]");
    const suggestions = widget.querySelector("[data-skill-suggestions]");
    const addButton = widget.querySelector("[data-skill-add-button]");
    const form = widget.querySelector("[data-skill-form]");

    if (!suggestUrl || !addUrl || !list || !input || !suggestions || !addButton || !form) {
      return;
    }

    function clearSuggestions() {
      suggestions.innerHTML = "";
      suggestions.hidden = true;
    }

    function removeEmptyMessage() {
      const emptyMessage = list.querySelector(".skills-empty");

      if (emptyMessage) {
        emptyMessage.remove();
      }
    }

    function ensureEmptyMessage() {
      const hasSkills = list.querySelector("[data-skill-id]") !== null;
      const hasEmptyMessage = list.querySelector(".skills-empty") !== null;

      if (!hasSkills && !hasEmptyMessage) {
        list.appendChild(createElement("span", { class: "skills-empty" }, "Навыки пока не добавлены."));
      }
    }

    function renderSuggestion(skill) {
      const button = createElement(
        "button",
        {
          type: "button",
          "data-suggestion-skill-id": skill.id,
          class: "skill-suggestion",
        },
        skill.name
      );

      button.addEventListener("click", async () => {
        try {
          const data = await requestJson(addUrl, {
            method: "POST",
            body: JSON.stringify({
              skill_id: skill.id,
            }),
          });

          if (data.status === "ok" && data.added) {
            addSkillTag(data.skill_id, data.name, data.remove_url);
          }

          input.value = "";
          clearSuggestions();
        } catch (error) {
          alert(error.message);
        }
      });

      return button;
    }

    function renderCreateSuggestion(name) {
      const button = createElement(
        "button",
        {
          type: "button",
          "data-create-skill": name,
          class: "skill-suggestion skill-suggestion-create",
        },
        `Создать «${name}»`
      );

      button.addEventListener("click", async () => {
        await createSkillByName(name);
      });

      return button;
    }

    function addSkillTag(skillId, skillName, removeUrl) {
      removeEmptyMessage();

      if (list.querySelector(`[data-skill-id="${skillId}"]`)) {
        return;
      }

      const tag = createElement("span", {
        class: "skill-tag",
        "data-skill-id": skillId,
      });

      const name = createElement("span", {}, skillName);

      const removeButton = createElement(
        "button",
        {
          type: "button",
          class: "skill-tag-remove",
          "data-skill-remove-button": "",
          "data-remove-url": removeUrl,
          "aria-label": `Удалить навык ${skillName}`,
        },
        "×"
      );

      tag.appendChild(name);
      tag.appendChild(removeButton);
      list.appendChild(tag);
    }

    async function loadSuggestions() {
      const query = input.value.trim();

      if (!query) {
        clearSuggestions();
        return;
      }

      try {
        const response = await fetch(`${suggestUrl}?q=${encodeURIComponent(query)}`, {
          credentials: "same-origin",
        });

        if (!response.ok) {
          throw new Error("Не удалось загрузить подсказки.");
        }

        const skills = await response.json();

        suggestions.innerHTML = "";

        skills.forEach((skill) => {
          suggestions.appendChild(renderSuggestion(skill));
        });

        const hasExactMatch = skills.some(
          (skill) => skill.name.toLowerCase() === query.toLowerCase()
        );

        if (!hasExactMatch) {
          suggestions.appendChild(renderCreateSuggestion(query));
        }

        suggestions.hidden = false;
      } catch (error) {
        clearSuggestions();
        alert(error.message);
      }
    }

    async function createSkillByName(name) {
      const normalizedName = name.trim();

      if (!normalizedName) {
        return;
      }

      try {
        const data = await requestJson(addUrl, {
          method: "POST",
          body: JSON.stringify({
            name: normalizedName,
          }),
        });

        if (data.status === "ok" && data.added) {
          addSkillTag(data.skill_id, data.name, data.remove_url);
        }

        input.value = "";
        clearSuggestions();
      } catch (error) {
        alert(error.message);
      }
    }

    const debouncedLoadSuggestions = debounce(loadSuggestions, 250);

    input.addEventListener("input", debouncedLoadSuggestions);

    addButton.addEventListener("click", () => {
      form.hidden = false;
      input.focus();
    });

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      await createSkillByName(input.value);
    });

    document.addEventListener(
      "click",
      async (event) => {
        const removeButton = event.target.closest("[data-skill-remove-button]");

        if (!removeButton || !widget.contains(removeButton)) {
          return;
        }

        event.preventDefault();
        event.stopPropagation();

        const removeUrl = removeButton.dataset.removeUrl;
        const tag = removeButton.closest("[data-skill-id]");

        if (!removeUrl || !tag) {
          return;
        }

        try {
          const data = await requestJson(removeUrl, {
            method: "POST",
            body: JSON.stringify({}),
          });

          if (data.status === "ok") {
            tag.remove();
            ensureEmptyMessage();
          }
        } catch (error) {
          alert(error.message);
        }
      },
      true
    );

    document.addEventListener("click", (event) => {
      if (!widget.contains(event.target)) {
        clearSuggestions();
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-skill-widget]").forEach(initSkillWidget);
  });
})();