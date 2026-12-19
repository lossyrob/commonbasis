extern crate proc_macro;

#[proc_macro]
pub fn value(_: proc_macro::TokenStream) -> proc_macro::TokenStream {
    "11u32".parse().unwrap()
}
