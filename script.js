/* =========================================================
   GLOBETROTTER - MAIN JAVASCRIPT
   ========================================================= */


/* =========================================================
   MOBILE NAVIGATION
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    const menuButton =
        document.getElementById("mobileMenuButton");

    const navLinks =
        document.getElementById("navLinks");


    if (menuButton && navLinks) {

        menuButton.addEventListener(
            "click",
            function () {

                navLinks.classList.toggle("active");

            }
        );


        const links =
            navLinks.querySelectorAll("a");


        links.forEach(function (link) {

            link.addEventListener(
                "click",
                function () {

                    navLinks.classList.remove("active");

                }
            );

        });

    }


    /* =====================================================
       AUTO-HIDE FLASH MESSAGES
       ===================================================== */

    const flashMessages =
        document.querySelectorAll(".flash-message");


    flashMessages.forEach(function (message) {

        setTimeout(function () {

            message.style.opacity = "0";

            message.style.transform =
                "translateY(-5px)";

            message.style.transition =
                "opacity 0.4s ease, transform 0.4s ease";


            setTimeout(function () {

                message.remove();

            }, 400);

        }, 4000);

    });


    /* =====================================================
       CONFIRM DELETE ACTIONS
       ===================================================== */

    const deleteButtons =
        document.querySelectorAll(
            ".danger-button"
        );


    deleteButtons.forEach(function (button) {

        button.addEventListener(
            "click",
            function (event) {

                const confirmed =
                    confirm(
                        "Are you sure you want to delete this?"
                    );


                if (!confirmed) {

                    event.preventDefault();

                }

            }
        );

    });


    /* =====================================================
       DATE VALIDATION
       ===================================================== */

    const startDate =
        document.querySelector(
            'input[name="start_date"]'
        );


    const endDate =
        document.querySelector(
            'input[name="end_date"]'
        );


    if (startDate && endDate) {

        startDate.addEventListener(
            "change",
            function () {

                if (
                    endDate.value &&
                    startDate.value > endDate.value
                ) {

                    endDate.value = "";

                    alert(
                        "End date cannot be before the start date."
                    );

                }

            }
        );


        endDate.addEventListener(
            "change",
            function () {

                if (
                    startDate.value &&
                    endDate.value < startDate.value
                ) {

                    endDate.value = "";

                    alert(
                        "End date cannot be before the start date."
                    );

                }

            }
        );

    }


    /* =====================================================
       NUMBER INPUT VALIDATION
       ===================================================== */

    const numberInputs =
        document.querySelectorAll(
            'input[type="number"]'
        );


    numberInputs.forEach(function (input) {

        input.addEventListener(
            "input",
            function () {

                if (input.value < 0) {

                    input.value = 0;

                }

            }
        );

    });


    /* =====================================================
       PREVENT DOUBLE FORM SUBMISSION
       ===================================================== */

    const forms =
        document.querySelectorAll("form");


    forms.forEach(function (form) {

        form.addEventListener(
            "submit",
            function () {

                const submitButton =
                    form.querySelector(
                        'button[type="submit"]'
                    );


                if (
                    submitButton &&
                    !submitButton.classList.contains(
                        "danger-button"
                    )
                ) {

                    setTimeout(function () {

                        submitButton.disabled = true;

                        submitButton.style.opacity =
                            "0.7";

                    }, 10);

                }

            }
        );

    });


    /* =====================================================
       SMOOTH SCROLL
       ===================================================== */

    const scrollLinks =
        document.querySelectorAll(
            'a[href^="#"]'
        );


    scrollLinks.forEach(function (link) {

        link.addEventListener(
            "click",
            function (event) {

                const targetId =
                    link.getAttribute("href");


                if (
                    targetId &&
                    targetId !== "#"
                ) {

                    const target =
                        document.querySelector(
                            targetId
                        );


                    if (target) {

                        event.preventDefault();


                        target.scrollIntoView({
                            behavior: "smooth",
                            block: "start"
                        });

                    }

                }

            }
        );

    });


    /* =====================================================
       BUDGET INPUT FORMATTING
       ===================================================== */

    const budgetInputs =
        document.querySelectorAll(
            'input[name="budget"], input[name="cost"]'
        );


    budgetInputs.forEach(function (input) {

        input.addEventListener(
            "blur",
            function () {

                if (
                    input.value !== "" &&
                    !isNaN(input.value)
                ) {

                    input.value =
                        parseFloat(
                            input.value
                        ).toFixed(2);

                }

            }
        );

    });


    /* =====================================================
       CURRENT YEAR
       ===================================================== */

    const yearElements =
        document.querySelectorAll(
            ".current-year"
        );


    yearElements.forEach(function (element) {

        element.textContent =
            new Date().getFullYear();

    });


});