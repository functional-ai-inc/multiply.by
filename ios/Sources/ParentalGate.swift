import UIKit

/// Asks a grown-up a sum before anything leaves the app (Safari, mail, the share sheet), as the
/// App Store's Kids category requires. The question is a number from 21 to 29 times a number
/// from 3 to 9: outside every times table the games teach (up to 20 x 20), easy for an adult.
/// The same question as ParentalGate.kt on Android. `target`, when given (a link's address), is
/// shown so the grown-up knows where it goes.
enum ParentalGate {

    static func ask(from vc: UIViewController, target: String? = nil, onPass: @escaping () -> Void) {
        guard vc.presentedViewController == nil else { return }
        let a = Int.random(in: 21...29)
        let b = Int.random(in: 3...9)
        let alert = UIAlertController(title: "Ask a grown-up",
                                      message: (target ?? "").isEmpty
                                          ? "This opens another app. What is \(a) × \(b)?"
                                          : "This opens another app:\n\n\(target!)\n\nWhat is \(a) × \(b)?",
                                      preferredStyle: .alert)
        alert.addTextField { field in
            field.keyboardType = .numberPad
            field.textAlignment = .center
            field.placeholder = "?"
            field.font = .systemFont(ofSize: 24)
        }
        alert.addAction(UIAlertAction(title: "Cancel", style: .cancel))
        alert.addAction(UIAlertAction(title: "OK", style: .default) { [weak alert] _ in
            let answer = alert?.textFields?.first?.text?.trimmingCharacters(in: .whitespaces)
            if answer == String(a * b) {
                onPass()
            } else {
                let no = UIAlertController(title: "Not quite", message: nil, preferredStyle: .alert)
                vc.present(no, animated: true)
                DispatchQueue.main.asyncAfter(deadline: .now() + 1.2) { no.dismiss(animated: true) }
            }
        })
        vc.present(alert, animated: true)
    }
}
