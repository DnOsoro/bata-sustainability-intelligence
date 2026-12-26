"use client";

import { useEffect, useRef, useState } from "react";
import { Pause, Play } from "lucide-react";

type Ribbon = {
  x: number;
  y: number;
  length: number;
  thickness: number;
  speed: number;
  phase: number;
};

const SHOE_COLORS = ["#c8102e", "#111111", "#2f6b55"];

export default function BataMotionBackground() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [paused, setPaused] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(false);

  useEffect(() => {
    const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setReducedMotion(preference.matches);
    update();
    preference.addEventListener("change", update);
    return () => preference.removeEventListener("change", update);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d");
    if (!canvas || !ctx || reducedMotion) return;

    let width = 0;
    let height = 0;
    let animationId = 0;
    let startTime = 0;

    const ribbons: Ribbon[] = Array.from({ length: 24 }, () => {
      const length = 7 + Math.random() * 10;
      const crossingTime = 17 + Math.random() * 23;
      return {
        x: Math.random(),
        y: Math.random(),
        length,
        thickness: 1.2 + Math.random() * 1.6,
        speed: 1 / crossingTime,
        phase: Math.random() * Math.PI * 2,
      };
    });

    const resize = () => {
      const ratio = Math.min(window.devicePixelRatio || 1, 1.5);
      width = window.innerWidth;
      height = window.innerHeight;
      canvas.width = Math.round(width * ratio);
      canvas.height = Math.round(height * ratio);
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    };

    const drawRibbon = (ribbon: Ribbon, time: number) => {
      const seconds = time / 1000;
      const x = ribbon.x * width +
        Math.sin(seconds * Math.PI * 2 / 10 + ribbon.phase) * 20;
      const y = ((ribbon.y - seconds * ribbon.speed) % 1 + 1) % 1 * height;
      const flutter = Math.sin(seconds * Math.PI * 2 / 1.5 + ribbon.phase) *
        ribbon.length * 0.18;
      const rocking = Math.sin(seconds * Math.PI * 2 / 5 + ribbon.phase) * 0.25;

      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(rocking);
      ctx.globalAlpha = 0.6;
      ctx.strokeStyle = "#d5001c";
      ctx.lineWidth = ribbon.thickness;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(-ribbon.length / 2, 0);
      ctx.bezierCurveTo(
        -ribbon.length / 4, -flutter,
        ribbon.length / 4, flutter,
        ribbon.length / 2, 0
      );
      ctx.stroke();
      ctx.restore();
    };

    const drawShoe = (x: number, y: number, color: string, angle: number) => {
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(angle);
      ctx.globalAlpha = 0.85;

      // Sneaker upper: toe points right.
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.moveTo(0, -3);
      ctx.lineTo(4, -7);
      ctx.lineTo(12, -7);
      ctx.lineTo(16, -3);
      ctx.lineTo(21, -1);
      ctx.lineTo(22, 3);
      ctx.lineTo(1, 3);
      ctx.quadraticCurveTo(-2, 1, 0, -3);
      ctx.fill();

      // White midsole.
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(0, 3, 22, 2);

      // Dark outsole.
      ctx.fillStyle = "#222222";
      ctx.fillRect(1, 5, 21, 1);

      // Two white laces.
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 0.8;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(8, -5);
      ctx.lineTo(12, -2);
      ctx.moveTo(11, -5);
      ctx.lineTo(15, -2);
      ctx.stroke();

      ctx.restore();
    };

    const drawShoeFormations = (time: number) => {
      const seconds = time / 1000;
      const speed = width * 170 / 1366;
      const formationDuration = 10;
      const formationInterval = 5;
      const formationWidth = 7 * 36 + 22;
      const latestFormation = Math.floor(seconds / formationInterval);

      for (
        let formation = Math.max(0, latestFormation - 1);
        formation <= latestFormation;
        formation++
      ) {
        const age = seconds - formation * formationInterval;
        if (age < 0 || age > formationDuration) continue;

        const startX = -formationWidth + speed * age;

        for (let index = 0; index < 8; index++) {
          const x = startX + index * 36;
          const wave = Math.sin(
            (x / 251) * Math.PI * 2 - age * 0.9
          ) * 16;
          const tilt = Math.sin(age * 1.3 + index * 0.16) *
            (17 * Math.PI / 180);

          drawShoe(
            x,
            height - 43 + wave,
            SHOE_COLORS[index % SHOE_COLORS.length],
            tilt
          );
        }
      }
    };

    const draw = (time: number) => {
      ctx.clearRect(0, 0, width, height);

      ribbons.forEach((ribbon) => drawRibbon(ribbon, time));
      drawShoeFormations(time);
    };

    const animate = (timestamp: number) => {
      if (!startTime) startTime = timestamp;
      draw(timestamp - startTime);
      if (!paused) {
        animationId = window.requestAnimationFrame(animate);
      }
    };

    resize();
    draw(0);
    window.addEventListener("resize", resize);

    if (!paused) {
      animationId = window.requestAnimationFrame(animate);
    }

    return () => {
      window.cancelAnimationFrame(animationId);
      window.removeEventListener("resize", resize);
    };
  }, [paused, reducedMotion]);

  if (reducedMotion) return null;

  return (
    <>
      <div className="bata-motion-layer" aria-hidden="true">
        <canvas ref={canvasRef} />
      </div>
      <button
        type="button"
        className="bata-motion-toggle"
        onClick={() => setPaused((value) => !value)}
        aria-label={paused ? "Play background animation" : "Pause background animation"}
        title={paused ? "Play background animation" : "Pause background animation"}
      >
        {paused ? <Play size={16} /> : <Pause size={16} />}
        <span>{paused ? "Play" : "Pause"}</span>
      </button>
    </>
  );
}
