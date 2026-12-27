import Foundation

/// A crate inside a link, exactly as the web app writes it, so the two can open each other's.
/// It holds only albums: nothing about the sender. Everything read back is checked, because anyone can write a link.
public enum CrateLink {
    static let picture = "https://i.scdn.co/image/", usual = "ab67616d0000b273"
    private static func word(_ s: String, _ range: ClosedRange<Int>) -> Bool { range.contains(s.utf8.count) && s.utf8.allSatisfy { (48 ... 57).contains($0) || (65 ... 90).contains($0) || (97 ... 122).contains($0) || $0 == 95 } }

    public static func text(for albums: [Album]) -> String {
        let rows: [[String]] = albums.compactMap { a in
            guard let id = a.spotifyID, word(id, 4 ... 40), let cover = a.cover?.absoluteString, cover.hasPrefix(picture) else { return nil }
            let pic = String(cover.dropFirst(picture.count)); guard word(pic, 4 ... 64) else { return nil }
            return [id, pic.hasPrefix(usual) ? "-" + pic.dropFirst(usual.count) : pic, String(a.name.prefix(90)), String(a.artist.prefix(60))]
        }
        let encoder = JSONEncoder(); encoder.outputFormatting = .withoutEscapingSlashes
        return (try? encoder.encode(rows))?.base64EncodedString().replacingOccurrences(of: "+", with: "-").replacingOccurrences(of: "/", with: "_").replacingOccurrences(of: "=", with: "") ?? ""
    }

    public static func albums(from text: String) -> [Album]? {
        guard text.utf8.count <= 9000 else { return nil }
        var plain = text.replacingOccurrences(of: "-", with: "+").replacingOccurrences(of: "_", with: "/"); while plain.utf8.count % 4 != 0 { plain += "=" }
        guard let data = Data(base64Encoded: plain), let rows = try? JSONSerialization.jsonObject(with: data) as? [Any] else { return nil }
        let found: [Album] = rows.prefix(24).compactMap { row in
            guard let r = row as? [Any], r.count >= 4, let id = r[0] as? String, let pic = r[1] as? String, let name = r[2] as? String, let artist = r[3] as? String, !name.isEmpty, word(id, 4 ... 40) else { return nil }
            let short = pic.hasPrefix("-"); guard word(short ? String(pic.dropFirst()) : pic, 4 ... 64) else { return nil }
            return Album(id: "x:" + id, name: String(name.prefix(90)), artist: String(artist.prefix(60)), cover: URL(string: picture + (short ? usual + pic.dropFirst() : pic)), link: URL(string: "https://open.spotify.com/album/" + id))
        }
        return found.isEmpty ? nil : found
    }

    /// The part after #crate= in a pasted message or link
    public static func albums(inMessage message: String) -> [Album]? {
        guard let mark = message.range(of: "#crate=") else { return nil }
        return albums(from: String(message[mark.upperBound...].prefix { $0.isASCII && ($0.isLetter || $0.isNumber || $0 == "-" || $0 == "_") }))
    }
}
