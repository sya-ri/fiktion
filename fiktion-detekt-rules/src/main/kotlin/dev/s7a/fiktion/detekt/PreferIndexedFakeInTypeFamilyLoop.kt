package dev.s7a.fiktion.detekt

import dev.detekt.api.AutoCorrectable
import dev.detekt.api.Config
import dev.detekt.api.Rule
import org.jetbrains.kotlin.psi.KtCallExpression
import org.jetbrains.kotlin.psi.KtFile
import org.jetbrains.kotlin.psi.KtLambdaExpression
import org.jetbrains.kotlin.psi.psiUtil.getStrictParentOfType

/**
 * Reports repeated type-argument fake calls in type-family loops.
 */
public class PreferIndexedFakeInTypeFamilyLoop(
    config: Config,
) : Rule(
        config = config,
        description = "Prefer indexed fake calls in type-family loops.",
    ),
    AutoCorrectable {
    private val indexedLoopCalls by indexedLoopCallsConfig()

    override fun visit(root: KtFile) {
        checkTypeFamilyFakeCalls(root, "to vary fake index in the loop", ::indexedReplacement)
    }

    private fun indexedReplacement(expression: KtCallExpression): String? {
        val loopIndex = expression.containingLoopIndexName(indexedLoopCalls) ?: return null
        val argumentIndex = expression.singleIntegerLiteralArgumentText() ?: return null
        return "${expression.calleeExpression?.text ?: return null}($loopIndex, argumentIndex = $argumentIndex)"
    }
}

private fun KtCallExpression.containingLoopIndexName(indexedLoopCalls: Set<String>): String? {
    val generator = containingOperationArgument(FiktionOperation.GeneratesBy) ?: return null
    return generateSequence(getStrictParentOfType<KtLambdaExpression>()) { lambda ->
        lambda.getStrictParentOfType<KtLambdaExpression>()
    }.firstNotNullOfOrNull { lambda ->
        if (lambda == generator || !generator.contains(lambda) || !lambda.isIndexedLoopLambda(indexedLoopCalls)) {
            return@firstNotNullOfOrNull null
        }

        val parameters = lambda.functionLiteral.valueParameters
        when (parameters.size) {
            0 -> IMPLICIT_LOOP_PARAMETER_NAME
            1 -> parameters.single().name
            else -> null
        }
    }
}

private const val IMPLICIT_LOOP_PARAMETER_NAME = "it"
