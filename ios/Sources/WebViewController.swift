import StoreKit
import UIKit
import WebKit

/// One full-screen WKWebView showing the multiply.by games from the app's own files
/// (SiteFiles), so the pages run unchanged: their links, localStorage and SOURCE's prompt page work
/// as on the website. Anything not bundled (other sites, mail, sharing) leaves the app only after
/// the parental gate. The iOS twin of MainActivity.kt (ANDROID.md, "How the app works").
final class WebViewController: UIViewController, WKNavigationDelegate, WKUIDelegate,
                               WKScriptMessageHandler {

    private let site = SiteFiles()
    private var web: WKWebView!

    static let background = UIColor(red: 0xFA / 255.0, green: 0xFA / 255.0, blue: 0xF9 / 255.0, alpha: 1)
    static let home = URL(string: SiteFiles.origin + "/")!

    override var preferredStatusBarStyle: UIStatusBarStyle { .darkContent }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = Self.background

        let config = WKWebViewConfiguration()
        config.setURLSchemeHandler(site, forURLScheme: SiteFiles.scheme)
        config.allowsInlineMediaPlayback = true
        config.dataDetectorTypes = []
        // Marks the app to the pages: a page that shows ads on the website creates no ad slots and
        // loads no ad script when navigator.userAgent contains "MultiplyByApp" (CLAUDE.md, ADS).
        let version = Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "1.0"
        config.applicationNameForUserAgent = "Mobile/15E148 MultiplyByApp/\(version)"
        let scripts = config.userContentController
        scripts.add(WeakHandler(self), name: "share")
        scripts.add(WeakHandler(self), name: "review")
        scripts.add(WeakHandler(self), name: "video")
        scripts.addUserScript(WKUserScript(source: Self.pageScript, injectionTime: .atDocumentStart,
                                           forMainFrameOnly: false))

        web = WKWebView(frame: .zero, configuration: config)
        web.navigationDelegate = self
        web.uiDelegate = self
        web.allowsBackForwardNavigationGestures = true   // back: swipe from the left edge
        web.allowsLinkPreview = false                    // no long-press preview or "Open in Safari"
        web.isOpaque = false
        web.backgroundColor = Self.background
        web.scrollView.backgroundColor = Self.background
        web.scrollView.bounces = false
        web.scrollView.contentInsetAdjustmentBehavior = .never
        #if DEBUG
        if #available(iOS 16.4, *) { web.isInspectable = true }   // Safari's Develop menu
        #endif

        // Edge to edge, with the page padded clear of the notch and the home bar.
        web.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(web)
        let safe = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([
            web.topAnchor.constraint(equalTo: safe.topAnchor),
            web.bottomAnchor.constraint(equalTo: safe.bottomAnchor),
            web.leadingAnchor.constraint(equalTo: safe.leadingAnchor),
            web.trailingAnchor.constraint(equalTo: safe.trailingAnchor),
        ])

        // Nothing is ever fetched from the network: the pages are self-contained. Block every
        // web request before the first page loads (a page that forgot the ad check, or anything
        // else, gets nothing).
        WKContentRuleListStore.default().compileContentRuleList(
            forIdentifier: "offline", encodedContentRuleList: Self.offlineRules
        ) { [weak self] list, error in
            guard let self else { return }
            if let list { scripts.add(list) } else { NSLog("content rules: %@", String(describing: error)) }
            self.web.load(URLRequest(url: Self.home))
        }
    }

    // MARK: Addresses

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { return decisionHandler(.cancel) }
        let mainFrame = action.targetFrame?.isMainFrame ?? true

        // https://multiply.by/... (the pages' absolute links): the same page from the app.
        if let local = SiteFiles.local(url) {
            decisionHandler(.cancel)
            if mainFrame { webView.load(URLRequest(url: local)) }
            return
        }
        if url.scheme == SiteFiles.scheme {
            let path = url.path.isEmpty ? "/" : url.path
            // Division was removed (2026-11-23); older game builds still link to it. As on the
            // website, /divide/ goes to the front page, inside the app.
            if path.hasPrefix("/divide") {
                decisionHandler(.cancel)
                webView.load(URLRequest(url: URL(string: SiteFiles.origin + "/")!))
                return
            }
            if site.isFolderWithoutSlash(path), var c = URLComponents(url: url, resolvingAgainstBaseURL: false) {
                decisionHandler(.cancel)                       // "/trains" -> "/trains/"
                c.path = path + "/"
                if let u = c.url { webView.load(URLRequest(url: u)) }
                return
            }
            return decisionHandler(.allow)                     // bundled, or the in-app 404 page
        }
        if ["about", "data", "blob"].contains(url.scheme ?? "") {
            return decisionHandler(.allow)
        }
        // Not bundled (other sites, mailto:, ...): Safari or the right app, after the gate (asked
        // once per address).
        decisionHandler(.cancel)
        guard mainFrame else { return }
        let target = url.scheme == "mailto"
            ? "Email to " + (url.absoluteString.dropFirst(7).split(separator: "?").first.map(String.init) ?? "")
            : url.absoluteString
        ParentalGate.ask(from: self, target: target, link: url.absoluteString) {
            UIApplication.shared.open(url)
        }
    }

    /// target="_blank" and window.open: in this same view (through decidePolicyFor).
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                 for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if action.targetFrame == nil { webView.load(action.request) }
        return nil
    }

    /// No long-press menu on links and pictures (it offers Open, Share, ...: a way out past the gate).
    func webView(_ webView: WKWebView, contextMenuConfigurationForElement elementInfo: WKContextMenuElementInfo,
                 completionHandler: @escaping (UIContextMenuConfiguration?) -> Void) {
        completionHandler(nil)
    }

    /// A page whose web content process ended (memory pressure) is shown again, not left blank.
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        webView.reload()
    }

    // MARK: alert(), confirm(), prompt() (WKWebView shows nothing for them on its own)

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler() })
        present(a, animated: true)
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "Cancel", style: .cancel) { _ in completionHandler(false) })
        a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(true) })
        present(a, animated: true)
    }

    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String,
                 defaultText: String?, initiatedByFrame frame: WKFrameInfo,
                 completionHandler: @escaping (String?) -> Void) {
        let a = UIAlertController(title: nil, message: prompt, preferredStyle: .alert)
        a.addTextField { $0.text = defaultText }
        a.addAction(UIAlertAction(title: "Cancel", style: .cancel) { _ in completionHandler(nil) })
        a.addAction(UIAlertAction(title: "OK", style: .default) { [weak a] _ in
            completionHandler(a?.textFields?.first?.text)
        })
        present(a, animated: true)
    }

    // MARK: Share

    /// navigator.share, replaced by pageScript: the text goes to the iOS share sheet after the
    /// parental gate, so the games take their phone path (layout.txt: SHARE THE SITE).
    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        if message.name == "video", message.frameInfo.isMainFrame {
            // The promo video is not bundled (pageScript, 5): Safari, after the gate.
            let video = URL(string: "https://multiply.by/#video")!
            ParentalGate.ask(from: self, target: video.absoluteString, link: video.absoluteString) {
                UIApplication.shared.open(video)
            }
            return
        }
        if message.name == "review", message.frameInfo.isMainFrame {
            // "Rate it on the App Store" (pageScript, 4): Apple's own rating sheet, in the app,
            // after the gate (a child's device). Apple decides whether it shows: at most three
            // times a year, and never in TestFlight builds.
            ParentalGate.ask(from: self) { [weak self] in
                if let scene = self?.view.window?.windowScene { AppStore.requestReview(in: scene) }
            }
            return
        }
        guard message.name == "share", message.frameInfo.isMainFrame,
              let d = message.body as? [String: Any] else { return }
        // A page that built its link from its own address would share the app's scheme.
        func real(_ s: String) -> String {
            s.replacingOccurrences(of: SiteFiles.origin, with: "https://multiply.by")
        }
        let link = real(d["url"] as? String ?? "")
        var text = real(d["text"] as? String ?? "")
        if !link.isEmpty && !text.contains(link) {            // the games' text already ends with it
            text = [text, link].filter { !$0.isEmpty }.joined(separator: "\n")
        }
        guard !text.isEmpty else { return }
        ParentalGate.ask(from: self) { [weak self] in
            guard let self else { return }
            let sheet = UIActivityViewController(activityItems: [text], applicationActivities: nil)
            if let pop = sheet.popoverPresentationController {   // iPad: a popover in the middle
                pop.sourceView = self.view
                pop.sourceRect = CGRect(x: self.view.bounds.midX, y: self.view.bounds.midY, width: 0, height: 0)
                pop.permittedArrowDirections = []
            }
            self.present(sheet, animated: true)
        }
    }

    // MARK: Scripts and rules

    /// Every web request is blocked; the app's own scheme is not a web request.
    static let offlineRules = """
        [{"trigger": {"url-filter": "^(https?|wss?)://"}, "action": {"type": "block"}}]
        """

    /// Run in every page before its own scripts:
    /// 1. Pictures, scripts and files the pages' scripts ask for at https://multiply.by/... (the
    ///    finish screen games grid, the front page strip) come from the app's scheme instead. Links
    ///    (<a href>) are left alone: decidePolicyFor turns them around when tapped.
    /// 2. navigator.share posts to the app (Share, above).
    /// 3. The division line of games built before 2026-11-23 is hidden (as HIDE_DIVISION_SCRIPT on
    ///    Android), and links and pictures get no long-press callout.
    /// 4. No Google Play links (App Review guideline 2.3.10).
    /// 5. Video (the promo video, not bundled) asks the parental gate and opens in Safari.
    static let pageScript = """
        (function () {
          var TO = '\(SiteFiles.origin)';
          var ANY = /https?:\\/\\/multiply\\.by(?=\\/|$)/gi;
          function fix(u) { return typeof u === 'string' ? u.replace(ANY, TO) : u; }
          function has(u) { return typeof u === 'string' && /https?:\\/\\/multiply\\.by/i.test(u); }

          [[window.HTMLImageElement, ['src', 'srcset']], [window.HTMLSourceElement, ['src', 'srcset']],
           [window.HTMLScriptElement, ['src']], [window.HTMLMediaElement, ['src']],
           [window.HTMLVideoElement, ['poster']], [window.HTMLLinkElement, ['href']],
           [window.HTMLIFrameElement, ['src']]].forEach(function (p) {
            if (!p[0]) return;
            p[1].forEach(function (name) {
              var d = Object.getOwnPropertyDescriptor(p[0].prototype, name);
              if (!d || !d.set) return;
              Object.defineProperty(p[0].prototype, name, { configurable: true, enumerable: d.enumerable,
                get: d.get, set: function (v) { d.set.call(this, fix(String(v))); } });
            });
          });
          var setAttr = Element.prototype.setAttribute;
          var ATTR = /^(src|srcset|href|poster)$/i;
          Element.prototype.setAttribute = function (n, v) {
            if (ATTR.test(n) && this.tagName !== 'A') v = fix(String(v));
            return setAttr.call(this, n, v);
          };
          // Elements made from HTML text (innerHTML): fixed as they are added.
          function scan(el) {
            if (el.nodeType !== 1) return;
            var all = [el].concat([].slice.call(el.querySelectorAll('img,source,script,audio,video,link,iframe')));
            all.forEach(function (e) {
              if (e.tagName === 'A') return;
              ['src', 'srcset', 'href', 'poster'].forEach(function (a) {
                var v = e.getAttribute(a);
                if (has(v)) setAttr.call(e, a, fix(v));
              });
            });
          }
          new MutationObserver(function (ms) {
            ms.forEach(function (m) { m.addedNodes.forEach(scan); });
          }).observe(document, { childList: true, subtree: true });
          if (window.fetch) {
            var f = window.fetch;
            window.fetch = function (input, init) {
              if (typeof input === 'string') input = fix(input);
              else if (window.URL && input instanceof URL) input = fix(input.href);
              return f.call(this, input, init);
            };
          }
          var open = XMLHttpRequest.prototype.open;
          XMLHttpRequest.prototype.open = function () {
            var a = [].slice.call(arguments);
            a[1] = fix(String(a[1]));
            return open.apply(this, a);
          };

          if (window === window.top && window.webkit && window.webkit.messageHandlers.share) {
            var share = function (d) {
              d = d || {};
              window.webkit.messageHandlers.share.postMessage(
                { title: String(d.title || ''), text: String(d.text || ''), url: String(d.url || '') });
              return Promise.resolve();
            };
            Object.defineProperty(navigator, 'share', { value: share, configurable: true });
            Object.defineProperty(navigator, 'canShare', { value: function () { return true; }, configurable: true });
          }

          function style() {
            var s = document.createElement('style');
            s.textContent = '#division-line, li:has(a[href*="multiply.by/divide"]),' +
              ' a[href*="multiply.by/divide"] { display: none !important; }' +
              ' a, img { -webkit-touch-callout: none !important; }';
            document.documentElement.appendChild(s);
          }
          if (document.documentElement) style();
          else {
            var o = new MutationObserver(function () {
              if (document.documentElement) { o.disconnect(); style(); }
            });
            o.observe(document, { childList: true });
          }

          // 4. No Google Play in the App Store app (App Review guideline 2.3.10, IOS.md): the
          //    footer's "Get the app" column (the smallest box around the badge that holds a
          //    heading; the footer menu and the other columns stay) goes, any other paragraph
          //    with a Play link goes (Build It's "Skip the build: get the ready-made app on Google
          //    Play."), and the Android card's trademark line names Android only. The footer's
          //    grid closes up to the columns left. The rating card (#rate-app, shown in the apps)
          //    stays, its link turned into "Rate it on the App Store": Apple's rating sheet
          //    (the "review" message).
          function noPlay() {
            var info = document.getElementById('site-info'), cols = null;
            [].slice.call(document.querySelectorAll('a[href*="play.google.com"]')).forEach(function (a) {
              if (!a.isConnected) return;
              if (a.closest('#rate-app')) {
                a.textContent = 'Rate it on the App Store';
                a.setAttribute('href', '#rate-app');
                a.removeAttribute('target');
                a.addEventListener('click', function (e) {
                  e.preventDefault();
                  if (window.webkit && window.webkit.messageHandlers.review) {
                    window.webkit.messageHandlers.review.postMessage('');
                  }
                });
                return;
              }
              var box = null;
              if (info && info.contains(a)) {
                box = a;
                while (box.parentElement !== info && !box.querySelector('h2')) box = box.parentElement;
                cols = box.parentElement;
              }
              box = box || a.closest('p, li') || a;
              box.parentNode.removeChild(box);
            });
            if (cols && getComputedStyle(cols).display === 'grid' &&
                getComputedStyle(cols).gridTemplateColumns.split(' ').length > cols.children.length) {
              cols.style.gridTemplateColumns = 'repeat(' + cols.children.length + ', minmax(0, 1fr))';
            }
            [].slice.call(document.querySelectorAll('p')).forEach(function (p) {
              if (p.children.length === 0 &&
                  p.textContent.trim() === 'Android and Google Play are trademarks of Google LLC.') {
                p.textContent = 'Android is a trademark of Google LLC.';
              }
            });
          }
          if (window === window.top) {
            if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', noPlay);
            else noPlay();
          }

          // 5. The promo video is not in the app (gather-assets.py leaves it out): Video (the
          //    footer's links to /#video, the front page's video button, an address ending in
          //    #video) asks the parental gate and opens it in Safari (the "video" message).
          //    window.openVideo is fixed here, before the footer's script tries to set it.
          if (window === window.top && window.webkit && window.webkit.messageHandlers.video) {
            var lastVideo = 0;
            var askVideo = function () {
              if (Date.now() - lastVideo < 1000) return;
              lastVideo = Date.now();
              if (location.hash === '#video') history.replaceState(null, '', location.pathname + location.search);
              window.webkit.messageHandlers.video.postMessage('');
            };
            Object.defineProperty(window, 'openVideo', { configurable: false,
              get: function () { return askVideo; }, set: function () {} });
            document.addEventListener('click', function (e) {
              var a = e.target.closest && e.target.closest('a[href]');
              if (!a || !/^[a-z]+:\\/\\/multiply\\.by\\/#video$/i.test(a.href)) return;
              e.preventDefault();
              e.stopImmediatePropagation();
              askVideo();
            }, true);
          }
        })();
        """
}

/// WKUserContentController keeps its handlers alive; this keeps it from keeping the controller.
private final class WeakHandler: NSObject, WKScriptMessageHandler {
    weak var target: WKScriptMessageHandler?
    init(_ target: WKScriptMessageHandler) { self.target = target }
    func userContentController(_ c: WKUserContentController, didReceive message: WKScriptMessage) {
        target?.userContentController(c, didReceive: message)
    }
}
