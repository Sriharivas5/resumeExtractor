import { useState } from "react";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const parseResume = async () => {
    if (!file) {
      alert("Please select a file");
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://127.0.0.1:8000/parse-resume", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      setResult(data);
    } catch (error) {
      console.error("Error:", error);
      alert("Error: " + error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h2>Test Resume Parser</h2>
      
      <input
        type="file"
        accept=".pdf,.docx"
        onChange={(e) => {
          setFile(e.target.files[0]);
          setResult(null);
        }}
      />
      
      <br /><br />
      
      <button onClick={parseResume} disabled={loading}>
        {loading ? "Parsing..." : "Parse Resume"}
      </button>
      
      {result && (
        <div style={{ marginTop: "20px", border: "1px solid #ccc", padding: "20px" }}>
          <h3>Results:</h3>
          <pre style={{ whiteSpace: "pre-wrap", backgroundColor: "#f5f5f5", padding: "10px" }}>
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}

export default App;