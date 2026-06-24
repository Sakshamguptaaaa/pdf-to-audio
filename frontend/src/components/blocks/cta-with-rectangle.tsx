"use client"

import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import React from "react"

interface CTAProps {
  badge?: {
    text: string
  }
  title: string
  description?: string
  withGlow?: boolean
  className?: string
  children?: React.ReactNode
}

export function CTASection({
  badge,
  title,
  description,
  withGlow = true,
  className,
  children
}: CTAProps) {
  return (
    <section className={cn("relative overflow-hidden w-full pt-0 md:pt-0 flex flex-col items-center justify-center", className)}>
      <div className="relative mx-auto flex w-full max-w-container flex-col items-center gap-6 px-8 py-12 text-center sm:gap-8 md:py-24 z-10">
        {/* Badge */}
        {badge && (
          <Badge
            variant="outline"
            className="opacity-0 animate-fade-in-up delay-100 border-white/20 bg-white/5 text-brand"
          >
            <span>{badge.text}</span>
          </Badge>
        )}

        {/* Title */}
        <h2 className="text-4xl font-bold sm:text-6xl opacity-0 animate-fade-in-up delay-200 tracking-tight text-white">
          {title}
        </h2>

        {/* Description */}
        {description && (
          <p className="text-muted-foreground opacity-0 animate-fade-in-up delay-300 max-w-2xl text-lg sm:text-xl">
            {description}
          </p>
        )}

        {/* Custom Injected Action Area */}
        <div className="mt-4 w-full max-w-3xl opacity-0 animate-fade-in-up delay-500 z-20">
          {children}
        </div>

        {/* Glow Effect */}
        {withGlow && (
          <div className="fade-top-lg pointer-events-none absolute inset-0 rounded-2xl shadow-glow opacity-0 animate-scale-in delay-700 -z-10" />
        )}
      </div>
    </section>
  )
}
