import SwiftUI

@main
struct CoursesApp: App { var body: some Scene { WindowGroup { ListeVue() } } }

struct ListeVue: View {
    @ObservedObject var modele = ListeModele()
    var body: some View {
        List {
            ForEach(modele.articles.indices, id: \.self) { i in
                HStack {
                    Image(systemName: modele.articles[i].pris ? "checkmark.circle.fill" : "circle")
                        .onTapGesture { modele.articles[i].pris.toggle(); modele.enregistre() }
                    Text(modele.articles[i].nom)
                }
            }
        }
        .onAppear { modele.charge() }
    }
}
