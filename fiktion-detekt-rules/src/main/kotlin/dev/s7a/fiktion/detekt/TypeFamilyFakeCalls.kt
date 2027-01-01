package dev.s7a.fiktion.detekt

import dev.detekt.api.DetektVisitor
import dev.detekt.api.Entity
import dev.detekt.api.Finding
import dev.detekt.api.Rule
import dev.detekt.api.config
import org.jetbrains.kotlin.psi.KtCallExpression
import org.jetbrains.kotlin.psi.KtFile

internal fun indexedLoopCallsConfig() = config(DEFAULT_INDEXED_LOOP_CALLS.toList()) { calls -> calls.toSet() }

internal fun Rule.checkTypeFamilyFakeCalls(
    root: KtFile,
    reason: String,
    replacementFor: (KtCallExpression) -> String?,
) {
    val replacements = mutableListOf<TextReplacement>()
    root.accept(
        object : DetektVisitor() {
            override fun visitCallExpression(expression: KtCallExpression) {
                super.visitCallExpression(expression)
                if (!expression.hasCallee(FiktionCall.Fake) || !expression.isInsideTypeFamilyGeneratesBy()) return
                val replacement = replacementFor(expression) ?: return
                report(
                    Finding(
                        entity = Entity.from(expression),
                        message = "Use `$replacement` instead of `${expression.text}` $reason.",
                    ),
                )
                if (autoCorrect) {
                    replacements += TextReplacement(expression.textRange.startOffset, expression.textRange.endOffset, replacement)
                }
            }
        },
    )
    root.applyReplacements(replacements)
}
