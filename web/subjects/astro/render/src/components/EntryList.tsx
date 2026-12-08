export default function EntryList({ list }: { list: number[] }) {
  return (
    <ul>
      {list.map((i) => (
        <li key={i}>Entry {i}</li>
      ))}
    </ul>
  );
}
