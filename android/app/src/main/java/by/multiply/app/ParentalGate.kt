package by.multiply.app

import android.app.Activity
import android.app.AlertDialog
import android.content.Context
import android.text.InputType
import android.view.Gravity
import android.view.WindowManager
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.Toast
import kotlin.random.Random

/**
 * Asks a grown-up a sum before anything leaves the app (the browser, the share sheet).
 * The question is a two-digit number times a one-digit number, with the first number from 21 to
 * 29: outside every times table the games teach (up to 20 x 20), easy enough for an adult.
 * `what` says what passing the gate does (which app opens, and a link's address), so the grown-up
 * knows where it goes.
 *
 * `link`, when given (the address a link opens), is remembered once the sum is answered: a later
 * tap on the same address opens with no question, also after the app restarts. Any other address,
 * even on the same site, asks again. The share sheet passes no address and is asked every time.
 * Clearing the app's storage forgets them.
 */
object ParentalGate {

    private const val PREFS = "parental_gate"
    private const val LINKS = "links"

    private fun allowed(activity: Activity): Set<String> =
        activity.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getStringSet(LINKS, null) ?: emptySet()

    private fun remember(activity: Activity, link: String) {
        val prefs = activity.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        prefs.edit().putStringSet(LINKS, allowed(activity) + link).apply()
    }

    fun ask(activity: Activity, what: String, link: String? = null, onPass: () -> Unit) {
        if (activity.isFinishing) return
        if (link != null && link in allowed(activity)) { onPass(); return }
        val a = Random.nextInt(21, 30)
        val b = Random.nextInt(3, 10)
        val input = EditText(activity).apply {
            inputType = InputType.TYPE_CLASS_NUMBER
            gravity = Gravity.CENTER
            textSize = 24f
            hint = "?"
        }
        val pad = (24 * activity.resources.displayMetrics.density).toInt()
        val box = FrameLayout(activity).apply {
            setPadding(pad, pad / 2, pad, 0)
            addView(input)
        }
        val dialog = AlertDialog.Builder(activity)
            .setTitle("Ask a grown-up")
            .setMessage("$what\n\nWhat is $a × $b?")
            .setView(box)
            .setPositiveButton("OK") { _, _ ->
                if (input.text.toString().trim() == (a * b).toString()) {
                    if (link != null) remember(activity, link)
                    onPass()
                } else Toast.makeText(activity, "Not quite", Toast.LENGTH_SHORT).show()
            }
            .setNegativeButton("Cancel", null)
            .create()
        dialog.window?.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE)
        dialog.show()
        input.requestFocus()
    }
}
