import Foundation
import WebKit

/// The pages and files of https://multiply.by bundled in the app, in its `site` folder (filled by
/// `python3 android/gather-assets.py --web ios/site`). `site/files.txt` lists every bundled file,
/// one site path per line without the leading slash, e.g. "trains/index.html".
///
/// WebKit does not let an app answer `https` requests, so the pages are served from the custom
/// scheme `multiplyby://multiply.by/...` (as SiteFiles.kt serves https://multiply.by/ on Android).
final class SiteFiles: NSObject, WKURLSchemeHandler {

    static let scheme = "multiplyby"
    static let host = "multiply.by"
    static let origin = "multiplyby://multiply.by"

    private let root: URL
    private let files: Set<String>

    override init() {
        root = Bundle.main.resourceURL!.appendingPathComponent("site", isDirectory: true)
        let list = (try? String(contentsOf: root.appendingPathComponent("files.txt"), encoding: .utf8)) ?? ""
        files = Set(list.split(whereSeparator: \.isNewline)
            .map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty })
        super.init()
    }

    /// The bundled file for a site path: "/" and "/trains/" mean their index.html.
    func fileFor(_ path: String) -> String? {
        var p = path.hasPrefix("/") ? String(path.dropFirst()) : path
        if p.isEmpty || p.hasSuffix("/") { p += "index.html" }
        return files.contains(p) ? p : nil
    }

    /// True when a path without its trailing slash ("/trains") names a bundled folder.
    func isFolderWithoutSlash(_ path: String) -> Bool {
        !path.hasSuffix("/") && fileFor(path + "/") != nil
    }

    /// https://multiply.by/... -> multiplyby://multiply.by/... (nil for any other address).
    static func local(_ url: URL) -> URL? {
        guard url.scheme == "https" || url.scheme == "http", url.host == host,
              var c = URLComponents(url: url, resolvingAgainstBaseURL: false) else { return nil }
        c.scheme = scheme
        c.port = nil
        if c.path.isEmpty { c.path = "/" }
        return c.url
    }

    // MARK: WKURLSchemeHandler

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        guard let url = task.request.url else { return }
        let path = url.path.isEmpty ? "/" : url.path
        guard url.host == SiteFiles.host, let file = fileFor(path),
              var data = try? Data(contentsOf: root.appendingPathComponent(file)) else {
            reply(task, url: url, status: 404, type: "text/html", data: Data(SiteFiles.notFoundPage.utf8))
            return
        }
        let type = SiteFiles.mimeType(file)
        if type == "text/html" || type == "text/css", let text = String(data: data, encoding: .utf8) {
            data = Data(SiteFiles.rewrite(text).utf8)
        }
        reply(task, url: url, status: 200, type: type, data: data)
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}

    private func reply(_ task: WKURLSchemeTask, url: URL, status: Int, type: String, data: Data) {
        let text = type.hasPrefix("text/") || type.hasSuffix("json") || type.hasSuffix("xml")
        let headers = [
            "Content-Type": text ? "\(type); charset=utf-8" : type,
            "Content-Length": String(data.count),
            // Every response is local; never let the web view cache a stale copy after an update.
            "Cache-Control": "no-cache",
        ]
        let response = HTTPURLResponse(url: url, statusCode: status, httpVersion: "HTTP/1.1",
                                       headerFields: headers)!
        task.didReceive(response)
        task.didReceive(data)
        task.didFinish()
    }

    /// Links and pictures written as https://multiply.by/... in href, src and action attributes
    /// and in CSS url(...) point to the app's own scheme. Text in the page (the prompt box SOURCE
    /// opens, the share text) is left alone, so a copied prompt keeps its real addresses. Done in
    /// memory as the file is served: the bundled page is never edited.
    static func rewrite(_ html: String) -> String {
        var s = html
        for (pattern, template) in [
            (#"(\s(?:href|src|action|poster)\s*=\s*["']?)https?://multiply\.by(?=[/"'\s>])"#, "$1\(SiteFiles.origin)"),
            (#"(url\(\s*["']?)https?://multiply\.by(?=/)"#, "$1\(SiteFiles.origin)"),
        ] {
            let re = try! NSRegularExpression(pattern: pattern, options: [.caseInsensitive])
            s = re.stringByReplacingMatches(in: s, range: NSRange(s.startIndex..., in: s),
                                            withTemplate: template)
        }
        return s
    }

    static func mimeType(_ file: String) -> String {
        switch (file as NSString).pathExtension.lowercased() {
        case "html", "htm": return "text/html"
        case "txt", "md": return "text/plain"
        case "js": return "text/javascript"
        case "css": return "text/css"
        case "json": return "application/json"
        case "webmanifest": return "application/manifest+json"
        case "xml": return "application/xml"
        case "png": return "image/png"
        case "jpg", "jpeg": return "image/jpeg"
        case "svg": return "image/svg+xml"
        case "webp": return "image/webp"
        case "ico": return "image/x-icon"
        case "mp3": return "audio/mpeg"
        case "ogg": return "audio/ogg"
        case "wav": return "audio/wav"
        case "mp4": return "video/mp4"
        default: return "application/octet-stream"
        }
    }

    static let notFoundPage = """
        <!doctype html><meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Not in the app</title>
        <body style="font-family:-apple-system,sans-serif;text-align:center;padding:48px 16px;background:#fafaf9">
        <h1 style="font-size:22px">This page is not in the app</h1>
        <p><a href="\(SiteFiles.origin)/" style="color:#2563eb;font-size:18px">Back to the game</a></p>
        </body>
        """
}
