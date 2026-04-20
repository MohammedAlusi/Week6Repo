function runAnalysis() {
    let text = document.getElementById("textInput").value;

    if (!text) {
        alert("Please enter text first!");
        return;
    }

    // fake result (later connect API)
    let confidence = Math.floor(Math.random() * 100);

    let bar = document.querySelector(".progress-bar");
    let sentiment = document.querySelector(".sentiment");

    bar.style.width = confidence + "%";

    if (confidence > 70) {
        sentiment.innerText = "Positive";
        sentiment.className = "sentiment positive";
    } else if (confidence > 40) {
        sentiment.innerText = "Neutral";
        sentiment.className = "sentiment neutral";
    } else {
        sentiment.innerText = "Negative";
        sentiment.className = "sentiment negative";
    }
}