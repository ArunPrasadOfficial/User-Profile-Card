"use strict";
const $ = (selector) => document.querySelector(selector);

// Fetch JSON with a timeout; throws an Error carrying a readable message.
async function api(url, method = "GET", body) {
  const options = { method, signal: AbortSignal.timeout(10000) };
  if (body !== undefined) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(body);
  }
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    throw new Error("Cannot reach the server. Check that it is running and try again.");
  }
  const data = await response.json().catch(() => null);
  if (!response.ok || data === null) {
    throw new Error((data && data.error) || "The request failed. Please try again.");
  }
  return data;
}

// Create an element; text is always set with textContent, never as HTML.
function el(tag, className = "", text = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

const showError = (message = "") => { $("#error").textContent = message; };

function renderCard(profile) {
  const image = el("img", "avatar");
  image.alt = `Photo of ${profile.name}`;
  image.referrerPolicy = "no-referrer";
  const note = el("small", "muted");
  image.addEventListener("error", () => {
    note.textContent = "The image could not be loaded. Check that the link points to an image.";
  });
  image.src = profile.image_url;
  $("#card").replaceChildren(el("div", "banner"), image,
    el("h2", "", profile.name), el("p", "", profile.bio), note);
}

function showFieldErrors(fields = {}) {
  document.querySelectorAll(".field-error").forEach((node) => {
    const message = fields[node.dataset.for] || "";
    node.textContent = message;
    $(`#${node.dataset.for}`).setAttribute("aria-invalid", Boolean(message));
  });
}

$("#bio").addEventListener("input", () => {
  $("#counter").textContent = `${$("#bio").value.trim().length} / 200`;
});

$("#form").addEventListener("submit", async (event) => {
  event.preventDefault();
  showError();
  showFieldErrors();
  $("#save").disabled = true;
  try {
    // Plain fetch here because the response carries per-field errors.
    const response = await fetch("/profile", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData($("#form")))),
      signal: AbortSignal.timeout(10000),
    });
    const data = await response.json();
    if (response.ok) {
      renderCard(data);
    } else {
      showError(data.error);
      showFieldErrors(data.fields);
    }
  } catch {
    showError("Cannot reach the server. Please try again.");
  } finally {
    $("#save").disabled = false;
  }
});
