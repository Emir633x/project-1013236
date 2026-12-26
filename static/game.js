const canvas = document.getElementById("hangman");
const ctx = canvas.getContext("2d");

const attempts = Number(canvas.dataset.attempts);
const mistakes = 6 - attempts;

ctx.strokeStyle = "white";
ctx.lineWidth = 4;

ctx.beginPath();

ctx.moveTo(30, 230);
ctx.lineTo(220, 230);

ctx.moveTo(70, 230);
ctx.lineTo(70, 20);
ctx.lineTo(160, 20);
ctx.lineTo(160, 50);

ctx.stroke();
// Head
if (mistakes >= 1) {
    ctx.beginPath();
    ctx.arc(160, 70, 20, 0, 2 * Math.PI);
    ctx.stroke();
}

// Body
if (mistakes >= 2) {
    ctx.beginPath();
    ctx.moveTo(160, 90);
    ctx.lineTo(160, 155);
    ctx.stroke();
}

// Left arm
if (mistakes >= 3) {
    ctx.beginPath();
    ctx.moveTo(160, 105);
    ctx.lineTo(125, 135);
    ctx.stroke();
}

// Right arm
if (mistakes >= 4) {
    ctx.beginPath();
    ctx.moveTo(160, 105);
    ctx.lineTo(195, 135);
    ctx.stroke();
}

// Left leg
if (mistakes >= 5) {
    ctx.beginPath();
    ctx.moveTo(160, 155);
    ctx.lineTo(130, 200);
    ctx.stroke();
}

// Right leg
if (mistakes >= 6) {
    ctx.beginPath();
    ctx.moveTo(160, 155);
    ctx.lineTo(190, 200);
    ctx.stroke();
}