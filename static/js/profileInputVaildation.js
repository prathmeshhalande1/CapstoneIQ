$(document).ready(function () {

    const form = $("form[action*='createProfile']");

    form.on("submit", function (e) {

        let isValid = true;

        let firstName = $("#firstName");
        let lastName = $("#lastName");
        let rollNumber = $("#rollNumber");
        let phoneNumber = $("#phoneNumber");
        let live = $("#live");
        let birthDay = $("#birthDay");
        let avatar = $("#avatar");

        // Clear previous errors
        form.find(".form-control").removeClass("is-invalid");

        // First Name
        if ($.trim(firstName.val()) !== "" &&
            !/^[a-zA-Z ]+$/.test(firstName.val().trim())) {
            firstName.addClass("is-invalid");
            firstName.attr("title", "First name can contain only letters.");
            isValid = false;
        }

        // Last Name
        if ($.trim(lastName.val()) !== "" &&
            !/^[a-zA-Z ]+$/.test(lastName.val().trim())) {
            lastName.addClass("is-invalid");
            lastName.attr("title", "Last name can contain only letters.");
            isValid = false;
        }
        
        // Phone Number
        if ($.trim(phoneNumber.val()) !== "" &&
            !/^\+?[0-9\s-]{10,15}$/.test(phoneNumber.val().trim())) {
            phoneNumber.addClass("is-invalid");
            phoneNumber.attr("title", "Enter a valid phone number.");
            isValid = false;
        }

        // Location
        if ($.trim(live.val()) !== "" && live.val().trim().length < 2) {
            live.addClass("is-invalid");
            live.attr("title", "Enter a valid location.");
            isValid = false;
        }

        // Birthday
        if (birthDay.val() !== "") {
            let selectedDate = new Date(birthDay.val());
            let today = new Date();
            today.setHours(0, 0, 0, 0);

            if (selectedDate >= today) {
                birthDay.addClass("is-invalid");
                birthDay.attr("title", "Birthday cannot be today or in the future.");
                isValid = false;
            }
        }

        // Avatar validation
        let file = avatar[0].files[0];

        if (file) {
            let allowedTypes = ["image/jpeg", "image/png", "image/webp"];

            if (!allowedTypes.includes(file.type)) {
                alert("Please upload a JPG, PNG, or WEBP image.");
                isValid = false;
            }
            else if (file.size > 5 * 1024 * 1024) {
                alert("Avatar image must be smaller than 5 MB.");
                isValid = false;
            }
        }

        // Stop submission
        if (!isValid) {
            e.preventDefault();
            form.find(".is-invalid").first().focus();
        }

    });

    // Remove error styling while typing
    form.find(".form-control").on("input change", function () {
        $(this).removeClass("is-invalid");
        $(this).removeAttr("title");
    });

});