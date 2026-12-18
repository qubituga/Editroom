import Foundation

/// 界面文字本地化：组件收到的是普通 String（标题、标签、枚举名等），
/// 直接 Text(string) 不会查 Localizable 表，所以显示前统一走这里。
/// 查不到词条时原样返回，用户自己的文件名、片段名不受影响。
extension String {
    var localized: String { NSLocalizedString(self, comment: "") }

    /// 先翻译再大写：英文小节标题全大写显示，中文不受影响。
    var localizedUppercased: String { localized.uppercased() }

    /// 带占位符的格式串翻译，如 "Remove %@"。
    func localizedFormat(_ args: CVarArg...) -> String {
        String(format: localized, arguments: args)
    }
}
