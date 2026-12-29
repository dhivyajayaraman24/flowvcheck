import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";

function App() {
  const [health, setHealth] = useState("checking");

  useEffect(() => {
    let active = true;

    fetch("/api/health")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Health check failed");
        }
        return response.json();
      })
      .then((payload) => {
        if (active) {
          setHealth(payload.status);
        }
      })
      .catch(() => {
        if (active) {
          setHealth("unavailable");
        }
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <main>
      <h1>Flow vcheck</h1>
      <p>Backend health: {health}</p>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);

