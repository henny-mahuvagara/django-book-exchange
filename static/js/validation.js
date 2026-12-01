/**
 * Client-side progressive enhancement and form validation helpers
 * for Community Library & Academic Book Exchange Hub.
 * Server-side Django validation remains the authoritative source of truth.
 */
(function () {
  "use strict";

  function normalizeIsbn(raw) {
    return (raw || "").replace(/[-\s]/g, "").toUpperCase();
  }

  function isValidIsbn10(code) {
    if (!/^\d{9}[\dX]$/.test(code)) return false;
    let sum = 0;
    for (let i = 0; i < 10; i += 1) {
      const ch = code[i];
      const digit = ch === "X" ? 10 : parseInt(ch, 10);
      sum += (i + 1) * digit;
    }
    return sum % 11 === 0;
  }

  function isValidIsbn13(code) {
    if (!/^(978|979)\d{10}$/.test(code)) return false;
    let sum = 0;
    for (let i = 0; i < 13; i += 1) {
      const weight = i % 2 === 0 ? 1 : 3;
      sum += parseInt(code[i], 10) * weight;
    }
    return sum % 10 === 0;
  }

  function validateIsbnField(input) {
    const cleaned = normalizeIsbn(input.value);
    if (!cleaned) {
      input.setCustomValidity("Please enter a 10-digit or 13-digit ISBN.");
      return;
    }
    if (cleaned.length === 10 && isValidIsbn10(cleaned)) {
      input.setCustomValidity("");
      return;
    }
    if (cleaned.length === 13 && isValidIsbn13(cleaned)) {
      input.setCustomValidity("");
      return;
    }
    input.setCustomValidity(
      "Enter a valid ISBN-10 or ISBN-13 with correct check digit."
    );
  }

  function validateCopyCounts(totalInput, availableInput, statusSelect) {
    if (!totalInput || !availableInput) return;
    const total = parseInt(totalInput.value, 10);
    const available = parseInt(availableInput.value, 10);

    if (!Number.isNaN(total) && !Number.isNaN(available) && available > total) {
      availableInput.setCustomValidity(
        "Available copies cannot exceed total copies."
      );
    } else {
      availableInput.setCustomValidity("");
    }

    if (statusSelect) {
      if (statusSelect.value === "available" && available === 0) {
        statusSelect.setCustomValidity(
          "Status cannot be 'Available' when available copies is 0."
        );
      } else {
        statusSelect.setCustomValidity("");
      }
    }
  }

  function setupImagePreviewAndValidation(fileInputId, previewImgId, maxMb, allowedExts) {
    const fileInput = document.getElementById(fileInputId);
    if (!fileInput) return;

    fileInput.addEventListener("change", function () {
      fileInput.setCustomValidity("");
      const file = fileInput.files && fileInput.files[0];
      if (!file) return;

      const name = file.name.toLowerCase();
      const extOk = allowedExts.some(function (ext) {
        return name.endsWith(ext);
      });
      if (!extOk) {
        fileInput.setCustomValidity(
          "Unsupported file type. Allowed: " + allowedExts.join(", ").toUpperCase()
        );
        fileInput.reportValidity();
        return;
      }

      if (file.size > maxMb * 1024 * 1024) {
        fileInput.setCustomValidity("File size must not exceed " + maxMb + " MB.");
        fileInput.reportValidity();
        return;
      }

      const preview = previewImgId ? document.getElementById(previewImgId) : null;
      if (preview && window.FileReader) {
        const reader = new FileReader();
        reader.onload = function (evt) {
          preview.src = evt.target.result;
        };
        reader.readAsDataURL(file);
      }
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    // Book form live validation
    const isbnInput = document.getElementById("id_isbn");
    if (isbnInput) {
      isbnInput.addEventListener("input", function () {
        validateIsbnField(isbnInput);
      });
      isbnInput.addEventListener("blur", function () {
        validateIsbnField(isbnInput);
      });
    }

    const totalCopies = document.getElementById("id_total_copies");
    const availableCopies = document.getElementById("id_available_copies");
    const statusSelect = document.getElementById("id_availability_status");
    if (totalCopies && availableCopies) {
      const syncCopies = function () {
        validateCopyCounts(totalCopies, availableCopies, statusSelect);
      };
      totalCopies.addEventListener("input", syncCopies);
      availableCopies.addEventListener("input", syncCopies);
      if (statusSelect) {
        statusSelect.addEventListener("change", syncCopies);
      }
    }

    // Inquiry form exchange-book conditional requirement
    const reqTypeSelect = document.getElementById("id_request_type");
    const exchangeWrap = document.getElementById("exchange-book-wrapper");
    const exchangeInput = document.getElementById("id_proposed_exchange_book");
    if (reqTypeSelect && exchangeInput) {
      const toggleExchangeField = function () {
        const isExchange = reqTypeSelect.value === "exchange";
        exchangeInput.required = isExchange;
        if (exchangeWrap) {
          exchangeWrap.classList.toggle("d-none", !isExchange);
        }
      };
      reqTypeSelect.addEventListener("change", toggleExchangeField);
      toggleExchangeField();
    }

    // Image previews & upload checks
    setupImagePreviewAndValidation("id_avatar", "avatar-preview", 2, [
      ".jpg",
      ".jpeg",
      ".png",
    ]);
    setupImagePreviewAndValidation("id_cover_image", "cover-preview", 3, [
      ".jpg",
      ".jpeg",
      ".png",
      ".webp",
    ]);

    // Bootstrap client-side validation feedback
    const validatedForms = document.querySelectorAll(".needs-validation");
    validatedForms.forEach(function (form) {
      form.addEventListener("submit", function (event) {
        if (isbnInput && form.contains(isbnInput)) {
          validateIsbnField(isbnInput);
        }
        if (totalCopies && availableCopies && form.contains(totalCopies)) {
          validateCopyCounts(totalCopies, availableCopies, statusSelect);
        }
        if (!form.checkValidity()) {
          event.preventDefault();
          event.stopPropagation();
        }
        form.classList.add("was-validated");
      });
    });
  });
})();
