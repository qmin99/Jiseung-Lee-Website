// index.html에 새 Tailwind 클래스를 쓰면 다시 빌드해야 반영됨:
//   npx -y tailwindcss@3.4.17 -i tailwind.input.css -o tailwind.css --minify
module.exports = {
  content: ["./index.html"],
  theme: { extend: {
    colors: { brand: { black: "#080808", dark: "#121212", gray: "#2a2a2a", light: "#e5e5e5", gold: "#c5a059", muted: "#9a9a9a" } },
    fontFamily: { sans: ['"Noto Sans KR"', "sans-serif"], serif: ['"Noto Serif KR"', "serif"], cinzel: ['"Cinzel"', "serif"], bebas: ['"Bebas Neue"', "sans-serif"], montserrat: ['"Montserrat"', "sans-serif"], pinyon: ['"Pinyon Script"', "cursive"] },
    keyframes: { shimmer: { "100%": { transform: "translateX(100%)" } } },
  } },
};
