(function () {
    "use strict";

    function initializeSectionPage() {

        // ==========================================
        // OPEN MODAL
        // ==========================================

        function openModal(modal) {
            if (!modal) return;

            modal.classList.remove("hidden");
            modal.classList.add("flex");

            document.body.style.overflow = "hidden";

            if (typeof lucide !== "undefined") {
                lucide.createIcons();
            }
        }


        // ==========================================
        // CLOSE MODAL
        // ==========================================

        function closeModal(modal) {
            if (!modal) return;

            modal.classList.add("hidden");
            modal.classList.remove("flex");

            const openModals = document.querySelectorAll(
                "[data-modal].flex"
            );

            if (openModals.length === 0) {
                document.body.style.overflow = "";
            }
        }


        // ==========================================
        // MODAL BUTTONS
        // ==========================================

        document.addEventListener("click", function (event) {

            const openButton = event.target.closest("[data-modal-open]");

            if (openButton) {
                const modalId = openButton.getAttribute("data-modal-open");
                const modal = document.getElementById(modalId);

                if (!modal) {
                    console.error("Modal not found:", modalId);
                    return;
                }

                openModal(modal);
                return;
            }


            const closeButton = event.target.closest("[data-modal-close]");

            if (closeButton) {
                closeModal(closeButton.closest("[data-modal]"));
                return;
            }


            if (event.target.matches("[data-modal]")) {
                closeModal(event.target);
                return;
            }


            // ==========================================
            // COPY ENROLLMENT CODE
            // ==========================================

            const copyButton = event.target.closest("[data-copy-code]");

            if (copyButton) {
                const code = copyButton.getAttribute("data-copy-code");

                if (!code) return;

                navigator.clipboard.writeText(code)
                    .then(function () {
                        copyButton.innerHTML = `
                            <i data-lucide="check" class="w-[13px] h-[13px]"></i>
                            Copied!
                        `;

                        if (typeof lucide !== "undefined") {
                            lucide.createIcons();
                        }

                        setTimeout(function () {
                            copyButton.innerHTML = `
                                <i data-lucide="copy" class="w-[13px] h-[13px]"></i>
                                Copy Enrollment Code
                            `;

                            if (typeof lucide !== "undefined") {
                                lucide.createIcons();
                            }
                        }, 1800);
                    })
                    .catch(function (error) {
                        console.error(
                            "Unable to copy enrollment code:",
                            error
                        );
                    });
            }

        });


        // ==========================================
        // ESCAPE KEY
        // ==========================================

        document.addEventListener("keydown", function (event) {

            if (event.key === "Escape") {
                document.querySelectorAll("[data-modal].flex").forEach(
                    function (modal) {
                        closeModal(modal);
                    }
                );
            }

        });


        // ==========================================
        // REOPEN EDIT MODAL AFTER VALIDATION ERRORS
        // ==========================================

        document.querySelectorAll(
            "[data-modal][data-reopen='true']"
        ).forEach(function (modal) {
            openModal(modal);
        });


        // ==========================================
        // OPEN ANNOUNCEMENT MODAL FROM DASHBOARD
        // ==========================================

        const params = new URLSearchParams(window.location.search);

        if (params.get("open_announcement") === "1") {

            const announcementModal = document.getElementById(
                "createAnnouncementModal"
            );

            if (announcementModal) {
                openModal(announcementModal);
            } else {
                console.error(
                    "Announcement modal not found: createAnnouncementModal"
                );
            }

            // Remove the query parameter
            params.delete("open_announcement");

            const remainingParams = params.toString();

            const newUrl =
                window.location.pathname +
                (remainingParams ? "?" + remainingParams : "") +
                window.location.hash;

            window.history.replaceState({}, "", newUrl);
        }


        // ==========================================
        // LUCIDE ICONS
        // ==========================================

        if (typeof lucide !== "undefined") {
            lucide.createIcons();
        }

    }


    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded",
            initializeSectionPage
        );
    } else {
        initializeSectionPage();
    }

})();