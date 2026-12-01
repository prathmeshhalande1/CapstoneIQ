    $(document).ready(function () {

        $("form").on("submit", function (e) {

            let isValid = true;

            let otp = $("input[name='otp']");
            let password = $("input[name='new_password']");
            let confirmPassword = $("input[name='confirm_password']");

            // Clear previous errors
            $(".form-control").removeClass("is-invalid");

            // OTP validation
            if ($.trim(otp.val()) === "") {
                otp.addClass("is-invalid");
                otp.attr("title", "OTP is required.");
                isValid = false;
            }
            else if (!/^[0-9]{6}$/.test(otp.val())) {
                otp.addClass("is-invalid");
                otp.attr("title", "OTP must contain exactly 6 digits.");
                isValid = false;
            }

            // Password validation
            if (password.val() === "") {
                password.addClass("is-invalid");
                password.attr("title", "New password is required.");
                isValid = false;
            }
            else if (password.val().length < 8) {
                password.addClass("is-invalid");
                password.attr("title", "Password must contain at least 8 characters.");
                isValid = false;
            }
            else if (!/[A-Z]/.test(password.val())) {
                password.addClass("is-invalid");
                password.attr("title", "Password must contain an uppercase letter.");
                isValid = false;
            }
            else if (!/[a-z]/.test(password.val())) {
                password.addClass("is-invalid");
                password.attr("title", "Password must contain a lowercase letter.");
                isValid = false;
            }
            else if (!/[0-9]/.test(password.val())) {
                password.addClass("is-invalid");
                password.attr("title", "Password must contain a number.");
                isValid = false;
            }

            // Confirm password validation
            if (confirmPassword.val() === "") {
                confirmPassword.addClass("is-invalid");
                confirmPassword.attr("title", "Please confirm your password.");
                isValid = false;
            }
            else if (password.val() !== confirmPassword.val()) {
                confirmPassword.addClass("is-invalid");
                confirmPassword.attr("title", "Passwords do not match.");
                isValid = false;
            }

            // Prevent submission
            if (!isValid) {
                e.preventDefault();
                $(".is-invalid").first().focus();
            }
        });

        // Remove error styling while typing
        $(".form-control").on("input", function () {
            $(this).removeClass("is-invalid");
            $(this).removeAttr("title");
        });

        // Allow only numeric OTP input
        $("input[name='otp']").on("input", function () {
            this.value = this.value.replace(/[^0-9]/g, "").slice(0, 6);
        });

    });