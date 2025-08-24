// تنظیمات API
const API_BASE = "http://127.0.0.1:8000/api/auth/";

// متغیرهای global
let currentPhone = "";
let currentOTPType = "";
let timerInterval = null;
let accessToken = localStorage.getItem("access_token");
let refreshToken = localStorage.getItem("refresh_token");

// تابع نمایش صفحه
function showPage(pageId) {
  document.querySelectorAll(".page").forEach((page) => {
    page.classList.remove("active");
  });
  document.getElementById(pageId).classList.add("active");

  // پاک کردن alertها
  clearAlerts();

  // اگر کاربر لاگین است و می‌خواهد به صفحه شروع برود
  if (pageId === "start-page" && accessToken) {
    showPage("dashboard-page");
    loadUserProfile();
    return;
  }
}

// تابع پاک کردن پیام‌ها
function clearAlerts() {
  document.querySelectorAll('[id$="-alert"]').forEach((alert) => {
    alert.innerHTML = "";
  });
}

// تابع نمایش پیام
function showAlert(containerId, message, type = "danger") {
  const container = document.getElementById(containerId);
  container.innerHTML = `<div class="alert alert-${type}">${message}</div>`;

  // حذف خودکار پیام بعد از 5 ثانیه
  setTimeout(() => {
    container.innerHTML = "";
  }, 5000);
}

// تابع ارسال درخواست به API
async function apiCall(
  endpoint,
  method = "POST",
  data = null,
  useAuth = false
) {
  const config = {
    method,
    headers: {
      "Content-Type": "application/json",
    },
  };

  if (useAuth && accessToken) {
    config.headers["Authorization"] = `Bearer ${accessToken}`;
  }

  if (data) {
    config.body = JSON.stringify(data);
  }

  try {
    const response = await fetch(API_BASE + endpoint, config);
    const result = await response.json();

    // اگر توکن منقضی شده، تلاش برای تجدید
    if (response.status === 401 && useAuth && refreshToken) {
      const refreshed = await refreshAccessToken();
      if (refreshed) {
        config.headers["Authorization"] = `Bearer ${accessToken}`;
        const retryResponse = await fetch(API_BASE + endpoint, config);
        return await retryResponse.json();
      }
    }

    return result;
  } catch (error) {
    console.error("API Error:", error);
    return {
      success: false,
      message: "خطا در اتصال به سرور. لطفاً مجدداً تلاش کنید.",
    };
  }
}

// تابع تجدید توکن
async function refreshAccessToken() {
  if (!refreshToken) return false;

  try {
    const response = await fetch(API_BASE + "token/refresh/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ refresh: refreshToken }),
    });

    const result = await response.json();

    if (result.access) {
      accessToken = result.access;
      localStorage.setItem("access_token", accessToken);
      return true;
    }

    // اگر refresh token هم منقضی شده
    logout();
    return false;
  } catch (error) {
    logout();
    return false;
  }
}

// انتخاب نوع ورود
function selectLoginType(type) {
  document.querySelectorAll(".login-option").forEach((option) => {
    option.classList.remove("selected");
  });
  event.target.closest(".login-option").classList.add("selected");

  if (type === "password") {
    showPage("password-login-page");
  } else if (type === "otp") {
    showPage("otp-login-page");
  }
}

// شروع تایمر
function startTimer(displayId, duration, onComplete) {
  let timeLeft = duration;

  if (timerInterval) {
    clearInterval(timerInterval);
  }

  const display = document.getElementById(displayId);

  timerInterval = setInterval(() => {
    const minutes = Math.floor(timeLeft / 60);
    const seconds = timeLeft % 60;

    display.textContent = `⏰ ${minutes}:${seconds
      .toString()
      .padStart(2, "0")} دقیقه باقی مانده`;

    if (timeLeft <= 0) {
      clearInterval(timerInterval);
      display.textContent = "⏰ کد منقضی شده";
      if (onComplete) onComplete();
    }

    timeLeft--;
  }, 1000);
}

// فعال کردن دکمه ارسال مجدد
function enableResendButton(buttonId) {
  const button = document.getElementById(buttonId);
  if (button) {
    button.disabled = false;
    button.textContent = button.textContent.replace("📱", "🔄");
  }
}

// غیرفعال کردن دکمه ارسال مجدد
function disableResendButton(buttonId, duration) {
  const button = document.getElementById(buttonId);
  if (button) {
    button.disabled = true;
    button.textContent = button.textContent.replace("🔄", "📱");
    setTimeout(() => enableResendButton(buttonId), duration * 1000);
  }
}

// تابع خروج
function logout() {
  // پاک کردن توکن‌ها
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
  accessToken = null;
  refreshToken = null;

  // ارسال درخواست logout به سرور
  if (accessToken) {
    apiCall("logout/", "POST", { refresh: refreshToken }, true);
  }

  // نمایش صفحه شروع
  showPage("start-page");
  showAlert("start-page", "با موفقیت خارج شدید", "success");
}

// بارگذاری اطلاعات کاربر
async function loadUserProfile() {
  if (!accessToken) {
    showPage("start-page");
    return;
  }

  const result = await apiCall("profile/", "GET", null, true);

  if (result.success) {
    const user = result.data.user;
    document.getElementById("user-info").innerHTML = `
                    <h3>👤 اطلاعات کاربری</h3>
                    <p><strong>نام:</strong> ${user.full_name}</p>
                    <p><strong>شماره تلفن:</strong> ${user.phone_number}</p>
                    <p><strong>ایمیل:</strong> ${user.email || "ثبت نشده"}</p>
                    <p><strong>آدرس:</strong> ${user.address || "ثبت نشده"}</p>
                    <p><strong>تاریخ عضویت:</strong> ${new Date(
                      user.date_joined
                    ).toLocaleDateString("fa-IR")}</p>
                    <p><strong>آخرین ورود:</strong> ${
                      user.last_login
                        ? new Date(user.last_login).toLocaleDateString("fa-IR")
                        : "هرگز"
                    }</p>
                `;

    // پر کردن فرم ویرایش
    document.getElementById("edit-first-name").value = user.first_name || "";
    document.getElementById("edit-last-name").value = user.last_name || "";
    document.getElementById("edit-email").value = user.email || "";
    document.getElementById("edit-address").value = user.address || "";
  } else {
    showAlert("dashboard-alert", result.message, "danger");
  }
}

// Event Listeners
document.addEventListener("DOMContentLoaded", function () {
  // بررسی وضعیت لاگین
  if (accessToken) {
    showPage("dashboard-page");
    loadUserProfile();
  }

  // فرم ثبت‌نام - مرحله 1
  document
    .getElementById("register-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const phone = document.getElementById("register-phone").value.trim();
      const submitBtn = e.target.querySelector('button[type="submit"]');

      if (!phone.match(/^09\d{9}$/)) {
        showAlert(
          "register-alert",
          "شماره تلفن باید به فرمت 09123456789 باشد",
          "danger"
        );
        return;
      }

      submitBtn.innerHTML = '📱 در حال ارسال... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall("send-otp/", "POST", {
        phone_number: phone,
        otp_type: "register",
      });

      submitBtn.innerHTML = "📱 ارسال کد تایید";
      submitBtn.disabled = false;

      if (result.success) {
        currentPhone = phone;
        currentOTPType = "register";
        document.getElementById("phone-display").textContent = phone;
        showPage("verify-otp-page");
        startTimer("timer-display", 300, () =>
          enableResendButton("resend-btn")
        );
        disableResendButton("resend-btn", 120);
      } else {
        showAlert("register-alert", result.message, "danger");
      }
    });

  // فرم تایید OTP
  document
    .getElementById("verify-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const code = document.getElementById("verify-code").value.trim();
      const submitBtn = e.target.querySelector('button[type="submit"]');

      if (!code.match(/^\d{6}$/)) {
        showAlert("verify-alert", "کد تایید باید 6 رقم باشد", "danger");
        return;
      }

      submitBtn.innerHTML = '✅ در حال تایید... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall("verify-otp/", "POST", {
        phone_number: currentPhone,
        code: code,
        otp_type: currentOTPType,
      });

      submitBtn.innerHTML = "✅ تایید";
      submitBtn.disabled = false;

      if (result.success) {
        clearInterval(timerInterval);

        if (currentOTPType === "register") {
          showPage("complete-profile-page");
        } else if (currentOTPType === "login") {
          // ذخیره توکن‌ها
          accessToken = result.data.tokens.access;
          refreshToken = result.data.tokens.refresh;
          localStorage.setItem("access_token", accessToken);
          localStorage.setItem("refresh_token", refreshToken);

          showPage("dashboard-page");
          loadUserProfile();
          showAlert(
            "dashboard-alert",
            "خوش آمدید! با موفقیت وارد شدید",
            "success"
          );
        } else if (currentOTPType === "password_reset") {
          document.getElementById("reset-phone-display").textContent =
            currentPhone;
          showPage("reset-password-page");
          startTimer("reset-timer-display", 300, () =>
            enableResendButton("resend-reset-btn")
          );
          disableResendButton("resend-reset-btn", 120);
        }
      } else {
        showAlert("verify-alert", result.message, "danger");
      }
    });

  // فرم تکمیل پروفایل
  document
    .getElementById("profile-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const firstName = document.getElementById("first-name").value.trim();
      const lastName = document.getElementById("last-name").value.trim();
      const password = document.getElementById("password").value;
      const passwordConfirm = document.getElementById("password-confirm").value;
      const submitBtn = e.target.querySelector('button[type="submit"]');

      if (password !== passwordConfirm) {
        showAlert(
          "profile-alert",
          "رمز عبور و تکرار آن یکسان نیستند",
          "danger"
        );
        return;
      }

      if (password.length < 8) {
        showAlert(
          "profile-alert",
          "رمز عبور باید حداقل 8 کاراکتر باشد",
          "danger"
        );
        return;
      }

      submitBtn.innerHTML = '✅ در حال تکمیل... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall("complete-profile/", "POST", {
        phone_number: currentPhone,
        first_name: firstName,
        last_name: lastName,
        password: password,
        password_confirm: passwordConfirm,
      });

      submitBtn.innerHTML = "✅ تکمیل ثبت‌نام";
      submitBtn.disabled = false;

      if (result.success) {
        // ذخیره توکن‌ها
        accessToken = result.data.tokens.access;
        refreshToken = result.data.tokens.refresh;
        localStorage.setItem("access_token", accessToken);
        localStorage.setItem("refresh_token", refreshToken);

        showPage("dashboard-page");
        loadUserProfile();
        showAlert(
          "dashboard-alert",
          "تبریک! ثبت‌نام شما با موفقیت تکمیل شد",
          "success"
        );
      } else {
        showAlert("profile-alert", result.message, "danger");
      }
    });

  // فرم ورود با رمز عبور
  document
    .getElementById("password-login-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const phone = document.getElementById("login-phone").value.trim();
      const password = document.getElementById("login-password").value;
      const submitBtn = e.target.querySelector('button[type="submit"]');

      if (!phone.match(/^09\d{9}$/)) {
        showAlert(
          "password-login-alert",
          "شماره تلفن باید به فرمت 09123456789 باشد",
          "danger"
        );
        return;
      }

      submitBtn.innerHTML = '🔑 در حال ورود... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall("login/", "POST", {
        phone_number: phone,
        password: password,
      });

      submitBtn.innerHTML = "🔑 ورود";
      submitBtn.disabled = false;

      if (result.success) {
        // ذخیره توکن‌ها
        accessToken = result.data.tokens.access;
        refreshToken = result.data.tokens.refresh;
        localStorage.setItem("access_token", accessToken);
        localStorage.setItem("refresh_token", refreshToken);

        showPage("dashboard-page");
        loadUserProfile();
        showAlert(
          "dashboard-alert",
          "خوش آمدید! با موفقیت وارد شدید",
          "success"
        );
      } else {
        showAlert("password-login-alert", result.message, "danger");
      }
    });

  // فرم ورود با OTP
  document
    .getElementById("otp-login-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const phone = document.getElementById("otp-login-phone").value.trim();
      const submitBtn = e.target.querySelector('button[type="submit"]');

      if (!phone.match(/^09\d{9}$/)) {
        showAlert(
          "otp-login-alert",
          "شماره تلفن باید به فرمت 09123456789 باشد",
          "danger"
        );
        return;
      }

      submitBtn.innerHTML = '📱 در حال ارسال... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall("send-otp/", "POST", {
        phone_number: phone,
        otp_type: "login",
      });

      submitBtn.innerHTML = "📱 ارسال کد ورود";
      submitBtn.disabled = false;

      if (result.success) {
        currentPhone = phone;
        currentOTPType = "login";
        document.getElementById("login-phone-display").textContent = phone;
        showPage("verify-login-otp-page");
        startTimer("login-timer-display", 300, () =>
          enableResendButton("resend-login-btn")
        );
        disableResendButton("resend-login-btn", 120);
      } else {
        showAlert("otp-login-alert", result.message, "danger");
      }
    });

  // فرم تایید OTP ورود
  document
    .getElementById("verify-login-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const code = document.getElementById("verify-login-code").value.trim();
      const submitBtn = e.target.querySelector('button[type="submit"]');

      if (!code.match(/^\d{6}$/)) {
        showAlert("verify-login-alert", "کد ورود باید 6 رقم باشد", "danger");
        return;
      }

      submitBtn.innerHTML = '🔑 در حال ورود... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall("verify-otp/", "POST", {
        phone_number: currentPhone,
        code: code,
        otp_type: "login",
      });

      submitBtn.innerHTML = "🔑 ورود";
      submitBtn.disabled = false;

      if (result.success) {
        clearInterval(timerInterval);

        // ذخیره توکن‌ها
        accessToken = result.data.tokens.access;
        refreshToken = result.data.tokens.refresh;
        localStorage.setItem("access_token", accessToken);
        localStorage.setItem("refresh_token", refreshToken);

        showPage("dashboard-page");
        loadUserProfile();
        showAlert(
          "dashboard-alert",
          "خوش آمدید! با موفقیت وارد شدید",
          "success"
        );
      } else {
        showAlert("verify-login-alert", result.message, "danger");
      }
    });

  // فرم فراموشی رمز عبور
  document
    .getElementById("forgot-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const phone = document.getElementById("forgot-phone").value.trim();
      const submitBtn = e.target.querySelector('button[type="submit"]');

      if (!phone.match(/^09\d{9}$/)) {
        showAlert(
          "forgot-alert",
          "شماره تلفن باید به فرمت 09123456789 باشد",
          "danger"
        );
        return;
      }

      submitBtn.innerHTML = '📱 در حال ارسال... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall("reset-password/", "POST", {
        phone_number: phone,
      });

      submitBtn.innerHTML = "📱 ارسال کد بازیابی";
      submitBtn.disabled = false;

      if (result.success) {
        currentPhone = phone;
        currentOTPType = "password_reset";
        // ارسال OTP برای بازیابی
        const otpResult = await apiCall("send-otp/", "POST", {
          phone_number: phone,
          otp_type: "password_reset",
        });

        if (otpResult.success) {
          showPage("verify-otp-page");
          document.getElementById("phone-display").textContent = phone;
          startTimer("timer-display", 300, () =>
            enableResendButton("resend-btn")
          );
          disableResendButton("resend-btn", 120);
        }
      } else {
        showAlert("forgot-alert", result.message, "danger");
      }
    });

  // فرم تنظیم رمز عبور جدید
  document
    .getElementById("reset-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const code = document.getElementById("reset-code").value.trim();
      const newPassword = document.getElementById("new-password").value;
      const newPasswordConfirm = document.getElementById(
        "new-password-confirm"
      ).value;
      const submitBtn = e.target.querySelector('button[type="submit"]');

      if (!code.match(/^\d{6}$/)) {
        showAlert("reset-alert", "کد بازیابی باید 6 رقم باشد", "danger");
        return;
      }

      if (newPassword !== newPasswordConfirm) {
        showAlert("reset-alert", "رمز عبور و تکرار آن یکسان نیستند", "danger");
        return;
      }

      if (newPassword.length < 8) {
        showAlert(
          "reset-alert",
          "رمز عبور باید حداقل 8 کاراکتر باشد",
          "danger"
        );
        return;
      }

      submitBtn.innerHTML = '🔐 در حال تنظیم... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall("reset-password/", "POST", {
        phone_number: currentPhone,
        code: code,
        password: newPassword,
        password_confirm: newPasswordConfirm,
      });

      submitBtn.innerHTML = "🔐 تنظیم رمز جدید";
      submitBtn.disabled = false;

      if (result.success) {
        clearInterval(timerInterval);
        showPage("password-login-page");
        showAlert(
          "password-login-alert",
          "رمز عبور با موفقیت تغییر یافت. اکنون با رمز جدید وارد شوید",
          "success"
        );
      } else {
        showAlert("reset-alert", result.message, "danger");
      }
    });

  // فرم ویرایش پروفایل
  document
    .getElementById("edit-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const firstName = document.getElementById("edit-first-name").value.trim();
      const lastName = document.getElementById("edit-last-name").value.trim();
      const email = document.getElementById("edit-email").value.trim();
      const address = document.getElementById("edit-address").value.trim();
      const submitBtn = e.target.querySelector('button[type="submit"]');

      submitBtn.innerHTML = '💾 در حال ذخیره... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall(
        "profile/update/",
        "PUT",
        {
          first_name: firstName,
          last_name: lastName,
          email: email || null,
          address: address || null,
        },
        true
      );

      submitBtn.innerHTML = "💾 ذخیره تغییرات";
      submitBtn.disabled = false;

      if (result.success) {
        showPage("dashboard-page");
        loadUserProfile();
        showAlert(
          "dashboard-alert",
          "اطلاعات با موفقیت بروزرسانی شد",
          "success"
        );
      } else {
        showAlert("edit-alert", result.message, "danger");
      }
    });

  // فرم تغییر رمز عبور
  document
    .getElementById("change-password-form")
    .addEventListener("submit", async function (e) {
      e.preventDefault();

      const oldPassword = document.getElementById("old-password").value;
      const newPassword = document.getElementById("change-new-password").value;
      const newPasswordConfirm = document.getElementById(
        "change-new-password-confirm"
      ).value;
      const submitBtn = e.target.querySelector('button[type="submit"]');

      if (newPassword !== newPasswordConfirm) {
        showAlert(
          "change-password-alert",
          "رمز عبور جدید و تکرار آن یکسان نیستند",
          "danger"
        );
        return;
      }

      if (newPassword.length < 8) {
        showAlert(
          "change-password-alert",
          "رمز عبور جدید باید حداقل 8 کاراکتر باشد",
          "danger"
        );
        return;
      }

      submitBtn.innerHTML = '🔐 در حال تغییر... <span class="loading"></span>';
      submitBtn.disabled = true;

      const result = await apiCall(
        "profile/change-password/",
        "POST",
        {
          old_password: oldPassword,
          new_password: newPassword,
          new_password_confirm: newPasswordConfirm,
        },
        true
      );

      submitBtn.innerHTML = "🔐 تغییر رمز عبور";
      submitBtn.disabled = false;

      if (result.success) {
        showPage("dashboard-page");
        showAlert(
          "dashboard-alert",
          "رمز عبور با موفقیت تغییر یافت",
          "success"
        );

        // پاک کردن فرم
        e.target.reset();
      } else {
        showAlert("change-password-alert", result.message, "danger");
      }
    });
});

// توابع ارسال مجدد
async function resendOTP() {
  const result = await apiCall("send-otp/", "POST", {
    phone_number: currentPhone,
    otp_type: currentOTPType,
  });

  if (result.success) {
    showAlert("verify-alert", "کد تایید مجدداً ارسال شد", "success");
    startTimer("timer-display", 300, () => enableResendButton("resend-btn"));
    disableResendButton("resend-btn", 120);
  } else {
    showAlert("verify-alert", result.message, "danger");
  }
}

async function resendLoginOTP() {
  const result = await apiCall("send-otp/", "POST", {
    phone_number: currentPhone,
    otp_type: "login",
  });

  if (result.success) {
    showAlert("verify-login-alert", "کد ورود مجدداً ارسال شد", "success");
    startTimer("login-timer-display", 300, () =>
      enableResendButton("resend-login-btn")
    );
    disableResendButton("resend-login-btn", 120);
  } else {
    showAlert("verify-login-alert", result.message, "danger");
  }
}

async function resendResetOTP() {
  const result = await apiCall("send-otp/", "POST", {
    phone_number: currentPhone,
    otp_type: "password_reset",
  });

  if (result.success) {
    showAlert("reset-alert", "کد بازیابی مجدداً ارسال شد", "success");
    startTimer("reset-timer-display", 300, () =>
      enableResendButton("resend-reset-btn")
    );
    disableResendButton("resend-reset-btn", 120);
  } else {
    showAlert("reset-alert", result.message, "danger");
  }
}
