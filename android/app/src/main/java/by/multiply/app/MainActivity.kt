package by.multiply.app

import android.annotation.SuppressLint
import android.content.ActivityNotFoundException
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.SystemClock
import android.util.Log
import android.webkit.RenderProcessGoneDetail
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.annotation.RequiresApi
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONObject

/**
 * One full-screen WebView showing the multiply.by games from the app's own files, at their real
 * addresses (https://multiply.by/...), so the pages run unchanged: their links, localStorage and
 * SOURCE's prompt page work as on the website. Anything not bundled (About, Build It, other sites,
 * sharing) leaves the app only after the parental gate.
 */
class MainActivity : ComponentActivity() {

    private lateinit var root: FrameLayout
    private lateinit var web: WebView
    private lateinit var site: SiteFiles

    // Page engine deaths (onRenderProcessGone) in the minute since the first one, so a page that
    // kills the engine every time it loads can't make the app reload it for ever.
    private var engineDeaths = 0
    private var firstEngineDeath = 0L

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        site = SiteFiles(assets)
        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG)

        // Draw edge to edge (required from Android 15) and pad the page clear of the system bars.
        WindowCompat.setDecorFitsSystemWindows(window, false)
        WindowCompat.getInsetsController(window, window.decorView).apply {
            isAppearanceLightStatusBars = true
            isAppearanceLightNavigationBars = true
        }
        root = FrameLayout(this).apply { setBackgroundColor(Color.parseColor("#FAFAF9")) }
        ViewCompat.setOnApplyWindowInsetsListener(root) { v, insets ->
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout())
            v.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            WindowInsetsCompat.CONSUMED
        }

        setContentView(root)
        newWebView()

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (web.canGoBack()) web.goBack()
                else {
                    isEnabled = false
                    onBackPressedDispatcher.onBackPressed()
                    isEnabled = true
                }
            }
        })

        if (savedInstanceState == null || web.restoreState(savedInstanceState) == null) {
            web.loadUrl(HOME)
        }
    }

    /** A new WebView in root, with the settings, the address rules and the page scripts. */
    @SuppressLint("SetJavaScriptEnabled")
    private fun newWebView() {
        web = WebView(this)
        root.addView(web, FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))
        web.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            allowFileAccess = false
            allowContentAccess = false
            setSupportMultipleWindows(false)   // target="_blank" links open in this WebView
            // Marks the app to the pages: a page that shows ads on the website creates no ad
            // slots and loads no ad script when navigator.userAgent contains "MultiplyByApp"
            // (ANDROID.md, "No ads anywhere in the app").
            userAgentString = "$userAgentString MultiplyByApp/${BuildConfig.VERSION_NAME}"
        }
        web.webViewClient = Client()
        setUpShare()          // both attach to this WebView, so a new one needs them again
        setUpHideParts()
        if (BuildConfig.AMAZON) setUpAmazon()
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        web.saveState(outState)
    }

    override fun onDestroy() {
        web.destroy()
        super.onDestroy()
    }

    private inner class Client : WebViewClient() {

        /**
         * The page engine (WebView's renderer, a separate process from Android 8) died: Android
         * killed it for memory, often while the app was in the background, or it crashed.
         * Unhandled, that closes the whole app (a crash in Play's Android vitals). Instead: a new
         * WebView reloads the page the child was on; if the engine dies again within a minute,
         * the front page; a third time, the app closes after all, rather than reload in a loop.
         * The game starts again from what it saved in localStorage; Back history is lost.
         */
        @RequiresApi(Build.VERSION_CODES.O)
        override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
            if (view !== web) return true            // a WebView already replaced
            val now = SystemClock.elapsedRealtime()
            if (engineDeaths == 0 || now - firstEngineDeath > 60_000) {
                engineDeaths = 0
                firstEngineDeath = now
            }
            engineDeaths++
            val url = view.url
            Log.w(TAG, "Page engine gone (crashed: ${detail.didCrash()}, " +
                "$engineDeaths in a minute) on $url")
            if (engineDeaths >= 3) return false      // the app closes
            root.removeView(view)
            view.destroy()
            newWebView()
            web.loadUrl(if (engineDeaths == 1 && url != null) url else HOME)
            return true
        }

        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
            val url = request.url
            if (isSite(url)) {
                // Division was removed (2026-11-23); older game builds still link to it. As on
                // the website, /divide/ goes to the front page, inside the app.
                if (url.path?.startsWith("/divide") == true) {
                    view.loadUrl("$ORIGIN/")
                    return true
                }
                if (site.fileFor(url.path) != null) return false      // bundled: load it here
                if (site.isFolderWithoutSlash(url.path)) {             // "/train" -> "/train/"
                    view.loadUrl(url.buildUpon().path(url.path + "/").build().toString())
                    return true
                }
            }
            if (!request.isForMainFrame) return true
            // The Amazon edition never sends anyone to Google Play: a Play listing link opens the
            // app's Amazon Appstore page instead (AMAZON_SCRIPT already rewrites the ones it finds).
            if (BuildConfig.AMAZON && url.host == "play.google.com") {
                val amazon = Uri.parse(AMAZON_LISTING)
                ParentalGate.ask(this@MainActivity, describe(amazon), AMAZON_LISTING) { openOutside(amazon) }
                return true
            }
            // Not bundled (other sites, mailto:, ...): the browser, after the gate (asked once
            // per address).
            ParentalGate.ask(this@MainActivity, describe(url), url.toString()) { openOutside(url) }
            return true
        }

        override fun shouldInterceptRequest(
            view: WebView, request: WebResourceRequest
        ): WebResourceResponse? {
            val url = request.url
            // Pages, prompts, pictures: all from the app. /sw.js is not bundled and gets a
            // 404 (the site no longer registers one; none is needed offline-first).
            if (isSite(url)) return site.response(url.path)
            // Nothing else is ever fetched: the pages are self-contained.
            return site.notFound()
        }
    }

    private fun isSite(url: Uri): Boolean =
        (url.scheme == "https" || url.scheme == "http") && url.host == "multiply.by"

    /** What the parental gate says a link does, before its sum. */
    private fun describe(url: Uri): String =
        if (url.scheme == "mailto")
            "This opens your email app, to write to " +
                (url.schemeSpecificPart ?: "").substringBefore('?') + "."
        else "This link leaves the app and opens in your web browser:\n\n$url"

    private fun openOutside(url: Uri) {
        try {
            startActivity(Intent(Intent.ACTION_VIEW, url).addCategory(Intent.CATEGORY_BROWSABLE))
        } catch (e: ActivityNotFoundException) {
            Toast.makeText(this, "No app can open this link", Toast.LENGTH_SHORT).show()
        }
    }

    /**
     * WebView has no navigator.share. Give the pages one that hands the text to Android's share
     * sheet (after the parental gate), so the games take their phone path (layout.txt: SHARE THE
     * SITE) instead of copying the link.
     */
    private fun setUpShare() {
        if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) return
        val origins = setOf(ORIGIN)
        WebViewCompat.addWebMessageListener(web, "MultiplyApp", origins) { _, message, _, isMainFrame, _ ->
            if (!isMainFrame) return@addWebMessageListener
            val data = try { JSONObject(message.data ?: "") } catch (e: Exception) { return@addWebMessageListener }
            if (data.optBoolean("video")) {          // VIDEO_SCRIPT: the browser, after the gate
                val video = Uri.parse(VIDEO)
                ParentalGate.ask(this, describe(video), VIDEO) { openOutside(video) }
                return@addWebMessageListener
            }
            val link = data.optString("url")
            val text = data.optString("text").let {   // the games' text already ends with the link
                if (link.isBlank() || it.contains(link)) it else listOf(it, link).filter { s -> s.isNotBlank() }.joinToString("\n")
            }
            if (text.isBlank()) return@addWebMessageListener
            val what = "This opens your phone's share menu, to send a link to Multiply.by."
            ParentalGate.ask(this, what) {
                val send = Intent(Intent.ACTION_SEND).apply {
                    type = "text/plain"
                    putExtra(Intent.EXTRA_TEXT, text)
                    data.optString("title").takeIf { it.isNotBlank() }
                        ?.let { putExtra(Intent.EXTRA_SUBJECT, it) }
                }
                startActivity(Intent.createChooser(send, null))
            }
        }
        if (WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
            WebViewCompat.addDocumentStartJavaScript(web, SHARE_SCRIPT, origins)
            WebViewCompat.addDocumentStartJavaScript(web, VIDEO_SCRIPT, origins)
        }
    }

    /**
     * Parts of the website's pages that the app does not show, hidden on every page before it is
     * drawn; the generated pages are not edited.
     * - The footer's "Get the app" column, below its one line of text: the Google Play badge with
     *   its Beta label, the public beta line and the trademark line (footer.txt, LEFT). The
     *   reader already has the app, so the column's title becomes "About the app".
     * - Division was removed from the site (2026-11-23), but games built before then still show
     *   "Next: learn division at divide.by" (`#division-line`) and About a "Learn division" item.
     */
    private fun setUpHideParts() {
        if (WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
            WebViewCompat.addDocumentStartJavaScript(web, HIDE_SCRIPT, setOf(ORIGIN))
        }
    }

    /**
     * The Amazon Appstore edition (-Pamazon): the Appstore rejects apps that link to another
     * store, and on a Fire tablet Google Play is not there. On every page, hide the Google Play
     * badge, its trademark line and the lines that offer the Play app, and turn "Rate it on Google
     * Play" into "Rate it on the Amazon Appstore". The generated pages are not edited.
     */
    private fun setUpAmazon() {
        if (WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
            WebViewCompat.addDocumentStartJavaScript(web, AMAZON_SCRIPT, setOf(ORIGIN))
        }
    }

    companion object {
        const val TAG = "MultiplyBy"   // app-test.py reads the engine deaths from the log
        const val ORIGIN = "https://multiply.by"
        const val HOME = "https://multiply.by/"
        /** The promo video: not bundled; opened in the browser after the gate (VIDEO_SCRIPT). */
        const val VIDEO = "https://multiply.by/#video"
        const val HIDE_SCRIPT = """
            (function () {
              function title() {
                var hs = document.querySelectorAll('#site-info h2');
                for (var i = 0; i < hs.length; i++) {
                  if (hs[i].textContent.trim() === 'Get the app') hs[i].textContent = 'About the app';
                }
              }
              if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', title);
              else title();
              function add() {
                var s = document.createElement('style');
                s.textContent = '#site-info .play-row, #site-info .play-badge,' +
                  ' #site-info .play-note, #site-info .play-tm, #division-line, li:has(a[href*="multiply.by/divide"]),' +
                  ' a[href*="multiply.by/divide"] { display: none !important; }';
                document.documentElement.appendChild(s);
              }
              if (document.documentElement) { add(); return; }
              // At document start there may be no <html> yet: add the style when it appears.
              var o = new MutationObserver(function () {
                if (document.documentElement) { o.disconnect(); add(); }
              });
              o.observe(document, { childList: true });
            })();
        """
        /** The app's page in the Amazon Appstore; on a Fire tablet it opens in the Appstore app. */
        const val AMAZON_LISTING = "https://www.amazon.com/gp/mas/dl/android?p=multiply.by.app"
        const val AMAZON_SCRIPT = """
            (function () {
              var LISTING = 'https://www.amazon.com/gp/mas/dl/android?p=multiply.by.app';
              function fix() {
                var links = document.querySelectorAll('a[href*="play.google.com"]');
                for (var i = 0; i < links.length; i++) {
                  var a = links[i];
                  if (a.classList.contains('rate-link')) {
                    a.href = LISTING;
                    a.textContent = 'Rate it on the Amazon Appstore';
                  } else {
                    (a.classList.contains('play-badge') ? a : (a.closest('p') || a)).style.display = 'none';
                  }
                }
                var ps = document.querySelectorAll('p');
                for (var j = 0; j < ps.length; j++) {
                  if (/trademarks of Google LLC/.test(ps[j].textContent)) ps[j].style.display = 'none';
                }
              }
              if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fix);
              else fix();
              window.addEventListener('load', fix);   // lines a page's own script adds late
            })();
        """
        const val SHARE_SCRIPT = """
            (function () {
              if (!window.MultiplyApp) return;
              navigator.share = function (d) {
                d = d || {};
                MultiplyApp.postMessage(JSON.stringify(
                  { title: d.title || '', text: d.text || '', url: d.url || '' }));
                return Promise.resolve();
              };
              navigator.canShare = function () { return true; };
            })();
        """
        const val VIDEO_SCRIPT = """
            (function () {
              // The promo video is not in the app: Video (the footer's links to /#video, the front
              // page's video button, an address ending in #video) asks the parental gate and opens
              // it in the browser. window.openVideo is fixed before the footer's script sets it.
              if (!window.MultiplyApp) return;
              var last = 0;
              function ask() {
                if (Date.now() - last < 1000) return;
                last = Date.now();
                if (location.hash === '#video') history.replaceState(null, '', location.pathname + location.search);
                MultiplyApp.postMessage(JSON.stringify({ video: true }));
              }
              Object.defineProperty(window, 'openVideo', { configurable: false,
                get: function () { return ask; }, set: function () {} });
              document.addEventListener('click', function (e) {
                var a = e.target.closest && e.target.closest('a[href]');
                if (!a || !/^[a-z]+:\/\/multiply\.by\/#video$/i.test(a.href)) return;
                e.preventDefault();
                e.stopImmediatePropagation();
                ask();
              }, true);
            })();
        """
    }
}
