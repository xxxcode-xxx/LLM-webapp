// src/components/ThemeToggle.tsx
import React, { useState, useEffect } from "react";

const ThemeToggle: React.FC = () => {
    const [theme, setTheme] = useState<"light" | "dark">("light");

    useEffect(() => {
        document.body.setAttribute("data-theme", theme);
    }, [theme]);

    const toggleTheme = () => {
        setTheme((prev) => (prev === "light" ? "dark" : "light"));
    };

    return (
        <button onClick={toggleTheme} style={{ margin: "1rem" }}>
            {theme === "light" ? "🌙 Dark Mode" : "🌞 Light Mode"}
        </button>
    );
};

export default ThemeToggle;
