// Optional local adapter. Compile with swiftc -parse-as-library apple.swift -o apple-policy
import Foundation
import FoundationModels

@Generable
enum Action: String, Codable {
    case select, clarify, review, inspect
}

@Generable
struct Proposal: Codable {
    var action: Action
    @Guide(description: "Exact source id for select or inspect. Empty string otherwise.")
    var source: String
}

@main
struct Adapter {
    static func main() async throws {
        guard SystemLanguageModel.default.availability == .available else {
            FileHandle.standardError.write(Data("Local Apple model unavailable\n".utf8))
            exit(2)
        }
        let request = String(decoding: FileHandle.standardInput.readDataToEndOfFile(), as: UTF8.self)
        let response = try await LanguageModelSession().respond(to: request, generating: Proposal.self)
        FileHandle.standardOutput.write(try JSONEncoder().encode(response.content))
    }
}
