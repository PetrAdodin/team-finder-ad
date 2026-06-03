document.addEventListener("DOMContentLoaded", () => {
  const avatarInput = document.querySelector('input[type="file"][name="avatar"]');
  const avatarPreview = document.querySelector("[data-avatar-preview]");

  if (!avatarInput || !avatarPreview) {
    return;
  }

  const originalSrc = avatarPreview.getAttribute("src");

  avatarInput.addEventListener("change", () => {
    const file = avatarInput.files && avatarInput.files[0];

    if (!file) {
      avatarPreview.setAttribute("src", originalSrc);
      return;
    }

    if (!file.type.startsWith("image/")) {
      avatarInput.value = "";
      avatarPreview.setAttribute("src", originalSrc);
      alert("Пожалуйста, выберите изображение.");
      return;
    }

    const reader = new FileReader();

    reader.onload = (event) => {
      avatarPreview.setAttribute("src", event.target.result);
    };

    reader.readAsDataURL(file);
  });
});