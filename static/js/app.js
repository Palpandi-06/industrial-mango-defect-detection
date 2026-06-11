// ======================================
// DOM ELEMENTS
// ======================================

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");

const imageInput =
document.getElementById("imageInput");

const previewImage =
document.getElementById("previewImage");

const capturedImage =
document.getElementById("captured_image");

const predictForm =
document.getElementById("predictForm");

const loader =
document.getElementById("loader");

let stream = null;

// ======================================
// START WEBCAM
// ======================================

async function startCamera() {

    try {

        stream =
        await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: false
        });

        video.srcObject = stream;

    }
    catch(error) {

        alert(
            "Unable to access webcam.\n\n" +
            error.message
        );

        console.error(error);
    }
}

// ======================================
// CAPTURE IMAGE
// ======================================

function captureImage() {

    if (!video.srcObject) {

        alert(
            "Start webcam first."
        );

        return;
    }

    canvas.width =
    video.videoWidth;

    canvas.height =
    video.videoHeight;

    const ctx =
    canvas.getContext("2d");

    ctx.drawImage(
        video,
        0,
        0,
        canvas.width,
        canvas.height
    );

    const imageData =
    canvas.toDataURL(
        "image/jpeg",
        0.95
    );

    capturedImage.value =
    imageData;

    previewImage.src =
    imageData;

    previewImage.style.display =
    "block";

    alert(
        "Image captured successfully."
    );
}

// ======================================
// FILE PREVIEW
// ======================================

if (imageInput) {

    imageInput.addEventListener(
        "change",
        function () {

            const file =
            this.files[0];

            if (!file) return;

            const reader =
            new FileReader();

            reader.onload =
            function (e) {

                previewImage.src =
                e.target.result;

                previewImage.style.display =
                "block";

                // remove webcam image if file chosen
                capturedImage.value = "";
            };

            reader.readAsDataURL(file);
        }
    );
}

// ======================================
// FORM SUBMIT VALIDATION
// ======================================

if (predictForm) {

    predictForm.addEventListener(
        "submit",
        function (e) {

            const uploadedFile =
            imageInput.files.length > 0;

            const webcamImage =
            capturedImage.value !== "";

            if (
                !uploadedFile &&
                !webcamImage
            ) {

                e.preventDefault();

                alert(
                    "Please upload or capture an image."
                );

                return;
            }

            loader.style.display =
            "flex";
        }
    );
}

// ======================================
// STOP CAMERA ON EXIT
// ======================================

window.addEventListener(
    "beforeunload",
    function () {

        if (stream) {

            stream
            .getTracks()
            .forEach(track => {

                track.stop();

            });
        }
    }
);

// ======================================
// OPTIONAL AUTO START
// ======================================

// Uncomment if desired

/*
window.onload = () => {
    startCamera();
};
*/