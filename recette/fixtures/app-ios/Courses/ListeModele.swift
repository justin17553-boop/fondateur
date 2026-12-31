import Foundation
import SwiftUI

struct Article: Codable, Identifiable { var id = UUID(); var nom: String; var pris = false }

class ListeModele: ObservableObject {
    @Published var articles: [Article] = []
    private var cache: [String: Data] = [:]
    let adresse = URL(string: "https://courses.exemple.test/liste.json")!

    func charge() {
        URLSession.shared.dataTask(with: adresse) { donnees, _, _ in
            self.cache["liste"] = donnees!
            self.articles = try! JSONDecoder().decode([Article].self, from: donnees!)
        }.resume()
    }

    func enregistre() {
        DispatchQueue.global().async {
            let d = try? JSONEncoder().encode(self.articles)
            self.cache["liste"] = d
            UserDefaults.standard.set(d, forKey: "liste")
        }
    }
}
