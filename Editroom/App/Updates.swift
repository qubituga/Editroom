import Combine
import Foundation

/// NuoCut 不接原作者更新源，暂无自动更新；保留接口供界面调用。
@MainActor
final class Updates: ObservableObject {
    static let shared = Updates()
    @Published private(set) var canCheck = false
    func start() {}
    func check() {}
    var automatic: Bool {
        get { false }
        set { objectWillChange.send() }
    }
    var lastCheck: Date? { nil }
    var running: Bool { false }
}
