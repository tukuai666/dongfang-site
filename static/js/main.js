// 导航以外的轻交互：移动端菜单关闭、表单防重复提交
document.addEventListener("click", (e) => {
  if (!e.target.closest(".site-header")) document.body.classList.remove("nav-open");
});
document.querySelectorAll("form").forEach((f) => {
  f.addEventListener("submit", () => {
    const btn = f.querySelector("button[type=submit]");
    if (btn) { btn.disabled = true; btn.textContent = "提交中…"; }
  });
});
