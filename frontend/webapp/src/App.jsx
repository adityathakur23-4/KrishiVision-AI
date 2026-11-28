
import { useState } from "react";
import Weather from "./Weather";

function App() {
  const [image, setImage] = useState(null);
  const [fileName, setFileName] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleImage = (event) => {
    const file = event.target.files[0];
    if (!file) return;

    if (!file.type.startsWith("image/")) {
      setError("Please select a valid image.");
      return;
    }

    setFileName(file.name);
    setSelectedFile(file);
    setImage(URL.createObjectURL(file));
    setResult(null);
    setError("");
  };

  const analyzeImage = async () => {
    if (!selectedFile) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(
        "http://127.0.0.1:8000/diagnose",
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Prediction failed");
      }

      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      minHeight: "100vh",
      background: "#f0f7ef",
      fontFamily: "Arial, sans-serif",
      color: "#17452b"
    }}>

      {/* Header */}
      <header style={{
        background: "#17452b",
        color: "white",
        padding: "22px 6%",
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center"
      }}>
        <h2>🌱 KrishiVision AI</h2>
        <span>Smart Farming Assistant</span>
      </header>

      <main style={{
        maxWidth: "1100px",
        margin: "auto",
        padding: "45px 20px"
      }}>

        {/* Welcome */}
        <section style={{ marginBottom: "35px" }}>
          <h1 style={{ fontSize: "36px", marginBottom: "12px" }}>
            Welcome to KrishiVision AI 🌱
          </h1>

          <p>
            AI-powered crop disease detection and farming assistance.
          </p>
        </section>

        {/* Upload Section */}
        <section style={{
          background: "#17452b",
          color: "white",
          borderRadius: "20px",
          padding: "40px 25px",
          textAlign: "center",
          marginBottom: "30px"
        }}>
          <h1>Protect Your Crops with AI</h1>

          <p style={{ margin: "15px 0 25px" }}>
            Upload a crop leaf image to identify possible diseases.
          </p>

          <div style={{
            background: "white",
            color: "#17452b",
            maxWidth: "600px",
            margin: "auto",
            padding: "35px 20px",
            borderRadius: "16px"
          }}>
            <h2>📷 Upload Crop Image</h2>

            <p style={{ margin: "12px 0 20px" }}>
              Select a clear leaf image from your device.
            </p>

            <input
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={handleImage}
            />

            {image && (
              <div style={{ marginTop: "25px" }}>
                <img
                  src={image}
                  alt="Selected crop leaf"
                  style={{
                    width: "220px",
                    maxWidth: "100%",
                    borderRadius: "12px"
                  }}
                />

                <p style={{ margin: "12px" }}>
                  Selected: {fileName}
                </p>

                <button
                  onClick={analyzeImage}
                  disabled={loading}
                  style={{
                    background: "#17452b",
                    color: "white",
                    border: "none",
                    padding: "13px 28px",
                    borderRadius: "8px",
                    cursor: "pointer"
                  }}
                >
                  {loading ? "Analyzing..." : "Analyze Image"}
                </button>
              </div>
            )}

            {error && (
              <p style={{ color: "red", marginTop: "20px" }}>
                {error}
              </p>
            )}
          </div>
        </section>

        {/* Diagnosis Results */}
        {result && (
          <section style={{
            background: "white",
            padding: "30px",
            borderRadius: "16px",
            marginBottom: "30px"
          }}>

            <h2>🔬 AI Diagnosis Result</h2>

            <h3 style={{ marginTop: "20px" }}>
              Disease: {result.predicted_disease}
            </h3>

            <p style={{ marginTop: "10px" }}>
              Confidence: {result.confidence}%
            </p>

            <p style={{
              color: "#777",
              fontSize: "13px",
              marginTop: "8px"
            }}>
              This is an AI-assisted prediction, not a confirmed diagnosis.
            </p>

            {/* Top 3 Predictions */}
            <h3 style={{ marginTop: "25px" }}>
              Top 3 Predictions
            </h3>

            {result.top_3_predictions?.map((item, index) => (
              <div key={index} style={{
                background: "#f0f7ef",
                padding: "12px",
                borderRadius: "8px",
                marginTop: "10px"
              }}>
                <p>
                  {item.disease} — {item.confidence}%
                </p>
              </div>
            ))}

            {/* Agricultural Advisory */}
            {result.agricultural_knowledge && (
              <div style={{ marginTop: "30px" }}>

                <h2>🌿 Agricultural Advisory</h2>

                <div style={{
                  background: "#f0f7ef",
                  padding: "20px",
                  borderRadius: "12px",
                  marginTop: "15px",
                  lineHeight: "1.8",
                  whiteSpace: "pre-wrap"
                }}>
                  {result.agricultural_knowledge.advisory ||
                    result.agricultural_knowledge.message}
                </div>

                {/* Sources */}
                {result.agricultural_knowledge.sources?.length > 0 && (
                  <div style={{ marginTop: "25px" }}>

                    <h3>📚 Retrieved Sources</h3>

                    {result.agricultural_knowledge.sources.map(
                      (source, index) => (
                        <div
                          key={index}
                          style={{
                            background: "#f0f7ef",
                            padding: "15px",
                            borderRadius: "10px",
                            marginTop: "12px"
                          }}
                        >
                          <p>
                            <strong>Document:</strong> {source.source}
                          </p>

                          <p>
                            <strong>Page:</strong> {source.page}
                          </p>

                          <p>
                            <strong>Similarity:</strong> {source.similarity}
                          </p>

                          <p>
                            <strong>Relevance:</strong> {source.relevance}
                          </p>
                        </div>
                      )
                    )}

                  </div>
                )}
              </div>
            )}
          </section>
        )}

        {/* Weather Feature */}
        <Weather />

        {/* Features */}
        <section style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
          gap: "20px"
        }}>

          {[
            ["🌿", "Crop Health", "Understand your crop condition."],
            ["🔍", "Disease Detection", "AI-assisted leaf disease identification."],
            ["💡", "Smart Advisory", "Get helpful farming recommendations."]
          ].map(([icon, title, description]) => (
            <div key={title} style={{
              background: "white",
              padding: "25px",
              borderRadius: "14px"
            }}>
              <h2>{icon} {title}</h2>

              <p style={{ marginTop: "12px" }}>
                {description}
              </p>
            </div>
          ))}

        </section>
      </main>

      {/* Footer */}
      <footer style={{
        textAlign: "center",
        padding: "25px"
      }}>
        © 2026 KrishiVision AI | Smart Agriculture 🌱
      </footer>

    </div>
  );
}

export default App;
