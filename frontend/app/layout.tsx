import type { Metadata } from "next";
import localFont from "next/font/local";
import "./globals.css";
const dmSans = localFont({
  src: "./fonts/dm-sans.ttf",
  variable: "--font-dm-sans",
  display: "swap",
});
export const metadata: Metadata = {
  title: "99Learn — property knowledge",
  description: "Learn property fundamentals with evidence-backed Quizzes.",
};
export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className={dmSans.variable}>{children}</body>
    </html>
  );
}
