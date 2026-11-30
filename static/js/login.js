    $(document).ready(function () {

        $("form").on("submit", function (e) {

            let isValid = true;

            let username = $("input[name='username']");
            let password = $("input[name='password']");

            // Clear previous errors
            $(".form-control").removeClass("is-invalid");

            // Username validation
            if ($.trim(username.val()) === "") {
                username.addClass("is-invalid");
                username.attr("title", "Please enter your username.");
                isValid = false;
            }

            // Password validation
            if ($.trim(password.val()) === "") {
                password.addClass("is-invalid");
                password.attr("title", "Please enter your password.");
                isValid = false;
            }
            else if (password.val().length < 8) {
                password.addClass("is-invalid");
                password.attr("title", "Password must be at least 8 characters.");
                isValid = false;
            }

            if (!isValid) {
                e.preventDefault();

                $(".is-invalid").first().focus();
            }
        });

        // Remove validation error while typing
        $(".form-control").on("input", function () {
            $(this).removeClass("is-invalid");
            $(this).removeAttr("title");
        });

    });