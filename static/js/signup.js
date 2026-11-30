$(document).ready(function () {

    $("form").on("submit", function (e) {

        let isValid = true;

        let username = $("input[name='username']");
        let email = $("input[name='email']");
        let password = $("input[name='password']");
        let confirmPassword = $("input[name='confirm_password']");

        $(".form-control").removeClass("is-invalid");

        if ($.trim(username.val()) === "") {
            username.addClass("is-invalid");
            username.attr("title", "Username is required.");
            isValid = false;
        }
        else if (username.val().trim().length < 3) {
            username.addClass("is-invalid");
            username.attr("title", "Username must contain at least 3 characters.");
            isValid = false;
        }

        let emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if ($.trim(email.val()) === "") {
            email.addClass("is-invalid");
            email.attr("title", "Email address is required.");
            isValid = false;
        }
        else if (!emailPattern.test(email.val().trim())) {
            email.addClass("is-invalid");
            email.attr("title", "Enter a valid email address.");
            isValid = false;
        }

        // Password validation
        if (password.val() === "") {
            password.addClass("is-invalid");
            password.attr("title", "Password is required.");
            isValid = false;
        }
        else if (password.val().length < 8) {
            password.addClass("is-invalid");
            password.attr("title", "Password must contain at least 8 characters.");
            isValid = false;
        }
        else if (!/[A-Z]/.test(password.val())) {
            password.addClass("is-invalid");
            password.attr("title", "Password must contain at least one uppercase letter.");
            isValid = false;
        }
        else if (!/[a-z]/.test(password.val())) {
            password.addClass("is-invalid");
            password.attr("title", "Password must contain at least one lowercase letter.");
            isValid = false;
        }
        else if (!/[0-9]/.test(password.val())) {
            password.addClass("is-invalid");
            password.attr("title", "Password must contain at least one number.");
            isValid = false;
        }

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

        if (!isValid) {
            e.preventDefault();

            $(".is-invalid").first().focus();
        }
    });

    $(".form-control").on("input", function () {
        $(this).removeClass("is-invalid");
        $(this).removeAttr("title");
    });

});